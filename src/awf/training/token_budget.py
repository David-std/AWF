"""Exact conversational token inventories, without weights, gradients or reserve reads."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path
from typing import Any, Protocol

from awf.training.external_corpus import _encode, _relative, _sha
from awf.training.manifest import BASE_MODEL, MODEL_REVISION, TrainingDataset, load_training_dataset


class ChatTokenizer(Protocol):
    def apply_chat_template(
        self,
        conversation: list[dict[str, str]],
        *,
        tokenize: bool,
        return_dict: bool,
        add_generation_prompt: bool,
    ) -> list[int]: ...


def token_rows(dataset: TrainingDataset, tokenizer: ChatTokenizer) -> list[dict[str, Any]]:
    """Use the same system/user/assistant messages as SFT, with truncation disabled."""
    from awf.training.runner import _dataset_view

    result: list[dict[str, Any]] = []
    for split, samples in (("train", dataset.train), ("validation", dataset.validation)):
        for row, chat in zip(samples, _dataset_view(samples), strict=True):
            full = tokenizer.apply_chat_template(
                chat["prompt"] + chat["completion"],
                tokenize=True,
                return_dict=False,
                add_generation_prompt=False,
            )
            prefix = tokenizer.apply_chat_template(
                chat["prompt"], tokenize=True, return_dict=False, add_generation_prompt=True
            )
            if (
                not isinstance(full, list)
                or not isinstance(prefix, list)
                or any(type(t) is not int or t < 0 for t in full + prefix)
                or not prefix
                or len(full) <= len(prefix)
                or full[: len(prefix)] != prefix
            ):
                raise ValueError("invalid or non-prefix conversational tokenization")
            result.append(
                {
                    "id": row["id"],
                    "split": split,
                    "language": row["language"],
                    "prompt_sha256": _sha(row["prompt"].encode()),
                    "completion_sha256": _sha(row["completion"].encode()),
                    "total_tokens": len(full),
                    "prompt_tokens": len(prefix),
                    "completion_tokens": len(full) - len(prefix),
                }
            )
    return result


def write_token_inventory(dataset: TrainingDataset, tokenizer: ChatTokenizer, output: Path) -> str:
    if output.exists() or output.is_symlink():
        raise ValueError("token inventory output must not exist")
    _relative(output.parent, output.name)
    rows = token_rows(dataset, tokenizer)
    payload = {
        "schema_version": "1.0.0",
        "dataset_manifest_sha256": dataset.manifest_sha256,
        "model_id": BASE_MODEL,
        "model_revision": MODEL_REVISION,
        "method": "RUNNER_CHAT_TEMPLATE_NO_TRUNCATION",
        "reserve_opened": False,
        "rows": rows,
    }
    raw = _encode(payload)
    if len(raw) > 16 * 1024 * 1024:
        raise ValueError("token inventory exceeds bounds")
    with output.open("xb") as stream:
        stream.write(raw)
    return _sha(raw)


def enforce_runtime_budget(
    dataset: TrainingDataset, tokenizer: ChatTokenizer, max_length: int
) -> None:
    """Fail before weight loading if current message formatting no longer fits."""
    for row in token_rows(dataset, tokenizer):
        if int(row["total_tokens"]) > max_length or int(row["prompt_tokens"]) >= max_length:
            raise ValueError("research example exceeds context; silent truncation forbidden")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure exact token lengths without training")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        data = load_training_dataset(
            args.manifest,
            expected_sha256=args.manifest_sha256,
            allow_synthetic_smoke=False,
            owner_authorized=False,
            allow_external_candidates=True,
        )
        # Only the pinned tokenizer is fetched; no model weights or remote model code.
        module = importlib.import_module("transformers")
        tokenizer = module.AutoTokenizer.from_pretrained(
            BASE_MODEL, revision=MODEL_REVISION, trust_remote_code=False
        )
        digest = write_token_inventory(data, tokenizer, args.output)
        print(
            json.dumps(
                {
                    "status": "TOKEN_LENGTHS_MEASURED",
                    "sha256": digest,
                    "train_rows": len(data.train),
                    "validation_rows": len(data.validation),
                    "reserve_opened": False,
                    "gradient_updates_observed": 0,
                }
            )
        )
        return 0
    except (OSError, ValueError, TypeError, ImportError, RuntimeError) as exc:
        print(f"AWF_ERROR [TOKEN_BUDGET_FAILED] {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
