"""Source-declared noncommercial research eligibility and lossless context filtering.

Published license declarations are recorded evidence, not independent chain-of-title
verification. This module does not authorize commercial use or redistribution.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from awf.training.external_corpus import (
    RESERVE_KIND,
    _encode,
    _pinned,
    _relative,
    _sha,
    _strict,
    validate_external_partitions,
)
from awf.training.manifest import BASE_MODEL, MODEL_REVISION, TrainingDataset, load_training_dataset

ROLE = "EXTERNAL_RESEARCH"
PURPOSE = "NONCOMMERCIAL_LOCAL_RESEARCH"
BASIS = "SOURCE_PUBLISHED_LICENSE_DECLARATIONS"


def _license_in_card(raw: bytes, expected: str) -> bool:
    lines = raw.decode("utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return False
    header = lines[1:end]
    positions = [i for i, line in enumerate(header) if line.startswith("license:")]
    if len(positions) != 1:
        return False
    i = positions[0]
    value = header[i].partition(":")[2].strip()
    if value:
        return value == expected
    values: list[str] = []
    for line in header[i + 1 :]:
        if not line.strip().startswith("- "):
            break
        values.append(line.strip().removeprefix("- "))
    return values == [expected]


def read_source_policy(
    path: Path, digest: object, evidence: Path
) -> tuple[dict[str, Any], dict[str, bytes]]:
    policy = _strict(_pinned(path, digest, limit=64 * 1024))
    if set(policy) != {
        "schema_version",
        "purpose",
        "basis",
        "commercial_use_authorized",
        "redistribution_authorized",
        "independently_verified",
        "sources",
    }:
        raise ValueError("invalid source policy fields")
    if (
        policy["schema_version"] != "1.0.0"
        or policy["purpose"] != PURPOSE
        or policy["basis"] != BASIS
        or policy["commercial_use_authorized"] is not False
        or policy["redistribution_authorized"] is not False
        or policy["independently_verified"] is not False
    ):
        raise ValueError("unsupported policy scope or independent-rights claim")
    sources = policy["sources"]
    if not isinstance(sources, list) or not 1 <= len(sources) <= 20:
        raise ValueError("source policy must name bounded sources")
    seen: set[str] = set()
    cards: dict[str, bytes] = {}
    for source in sources:
        if not isinstance(source, dict) or set(source) != {
            "repository",
            "revision",
            "declared_license",
            "card_file",
            "card_sha256",
            "source_url",
            "allowed_generators",
        }:
            raise ValueError("invalid source declaration")
        repo = source["repository"]
        if not isinstance(repo, str) or repo in seen or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            raise ValueError("invalid or duplicate source")
        seen.add(repo)
        if not isinstance(source["revision"], str) or not re.fullmatch(
            r"[a-f0-9]{40}", source["revision"]
        ):
            raise ValueError("source revision must be pinned")
        if source["declared_license"] not in {"mit", "apache-2.0", "cc-by-nc-4.0"}:
            raise ValueError("source license not reviewed for this research scope")
        if (
            source["source_url"]
            != f"https://huggingface.co/datasets/{repo}/raw/{source['revision']}/README.md"
        ):
            raise ValueError("source evidence URL/revision mismatch")
        name = source["card_file"]
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+\.md", name):
            raise ValueError("source card must have one safe filename")
        raw = _pinned(_relative(evidence, name), source["card_sha256"], limit=64 * 1024)
        if not _license_in_card(raw, source["declared_license"]):
            raise ValueError("declared license not present in pinned publisher card")
        if name in cards and cards[name] != raw:
            raise ValueError("evidence name collision")
        cards[name] = raw
        models = source["allowed_generators"]
        if not isinstance(models, list) or len(models) > 20:
            raise ValueError("invalid generator allowlist")
        if repo == "toloka/beemo" and not models:
            raise ValueError("Beemo requires explicit model-output terms review")
        model_ids: set[str] = set()
        for model in models:
            if not isinstance(model, dict) or set(model) != {
                "model",
                "revision",
                "license",
                "sha256",
                "card_file",
                "url",
            }:
                raise ValueError("invalid generator declaration")
            mid = model["model"]
            if (
                not isinstance(mid, str)
                or mid in model_ids
                or not re.fullmatch(r"[\w.-]+/[\w.-]+", mid)
            ):
                raise ValueError("invalid or duplicate generator")
            model_ids.add(mid)
            if (
                not isinstance(model["revision"], str)
                or model["license"] not in {"mit", "apache-2.0"}
            ) or not re.fullmatch(r"[a-f0-9]{40}", model["revision"]):
                raise ValueError("generator terms require a separate policy")
            if model["url"] != f"https://huggingface.co/{mid}/raw/{model['revision']}/README.md":
                raise ValueError("generator evidence URL mismatch")
            if not isinstance(model["card_file"], str) or not re.fullmatch(
                r"[A-Za-z0-9_.-]+\.md", model["card_file"]
            ):
                raise ValueError("generator card must have one safe filename")
            mraw = _pinned(
                _relative(evidence, model["card_file"]), model["sha256"], limit=128 * 1024
            )
            if not _license_in_card(mraw, model["license"]):
                raise ValueError("generator license not present in pinned evidence")
            if model["card_file"] in cards and cards[model["card_file"]] != mraw:
                raise ValueError("generator evidence name collision")
            cards[model["card_file"]] = mraw
    return policy, cards


def _eligible(row: dict[str, Any], source: dict[str, Any] | None) -> str | None:
    if source is None or row.get("revision") != source["revision"]:
        return "SOURCE_NOT_IN_PINNED_POLICY"
    models = source["allowed_generators"]
    if row["repository"] == "toloka/beemo":
        if row.get("source") != "beemo" or row.get("operation") != "expert_edit":
            return "BEEMO_FIELD_BINDING_UNKNOWN"
        generator = row.get("extra", {}).get("generator")
        if generator not in {m["model"] for m in models}:
            return "GENERATOR_TERMS_NOT_IN_POLICY"
    return None


def _token_index(tokens: dict[str, Any], source_sha256: str) -> dict[str, dict[str, Any]]:
    if (
        set(tokens)
        != {
            "schema_version",
            "dataset_manifest_sha256",
            "model_id",
            "model_revision",
            "method",
            "reserve_opened",
            "rows",
        }
        or tokens["schema_version"] != "1.0.0"
        or tokens["dataset_manifest_sha256"] != source_sha256
        or tokens["model_id"] != BASE_MODEL
        or tokens["model_revision"] != MODEL_REVISION
        or tokens["method"] != "RUNNER_CHAT_TEMPLATE_NO_TRUNCATION"
        or tokens["reserve_opened"] is not False
    ):
        raise ValueError("token inventory not bound to candidate/model/method")
    if not isinstance(tokens["rows"], list) or len(tokens["rows"]) > 50_000:
        raise ValueError("invalid token inventory rows")
    by_id: dict[str, dict[str, Any]] = {}
    for row in tokens["rows"]:
        if not isinstance(row, dict) or set(row) != {
            "id",
            "split",
            "language",
            "prompt_sha256",
            "completion_sha256",
            "total_tokens",
            "prompt_tokens",
            "completion_tokens",
        }:
            raise ValueError("invalid token row")
        ident = row["id"]
        if not isinstance(ident, str) or ident in by_id:
            raise ValueError("duplicate token row")
        if any(
            type(row[k]) is not int or row[k] <= 0
            for k in ("total_tokens", "prompt_tokens", "completion_tokens")
        ):
            raise ValueError("invalid token counts")
        if row["total_tokens"] != row["prompt_tokens"] + row["completion_tokens"]:
            raise ValueError("inconsistent token counts")
        by_id[ident] = row
    return by_id


def prepare_research(
    candidate: Path,
    *,
    candidate_sha256: str,
    token_inventory: Path,
    token_inventory_sha256: str,
    policy_path: Path,
    policy_sha256: str,
    evidence: Path,
    max_length: int,
    output: Path,
) -> dict[str, Any]:
    if type(max_length) is not int or not 64 <= max_length <= 1024:
        raise ValueError("context must fit the bounded training profiles")
    if output.exists() or output.is_symlink():
        raise ValueError("research output must not exist")
    for parent in output.parents:
        if parent.is_symlink():
            raise ValueError("symlink output ancestor")
    dataset = load_training_dataset(
        candidate,
        expected_sha256=candidate_sha256,
        allow_synthetic_smoke=False,
        owner_authorized=False,
        allow_external_candidates=True,
    )
    if dataset.role != "EXTERNAL_CANDIDATE":
        raise ValueError("research selection requires the original candidate role")
    policy, cards = read_source_policy(policy_path, policy_sha256, evidence)
    sources = {s["repository"]: s for s in policy["sources"]}
    tokens = _strict(_pinned(token_inventory, token_inventory_sha256))
    by_id = _token_index(tokens, candidate_sha256)
    all_examples = {r["id"] for r in dataset.train + dataset.validation}
    if set(by_id) != all_examples:
        raise ValueError("token inventory must cover exactly train and development")
    source_manifest = _strict(_pinned(candidate, candidate_sha256, limit=1024 * 1024))
    source_receipt = _strict(
        _pinned(
            candidate.parent / "preparation.json",
            source_manifest["preparation"]["sha256"],
            limit=128 * 1024,
        )
    )
    lineage_raw = _pinned(
        candidate.parent / "provenance.jsonl",
        source_receipt["provenance_sha256"],
        limit=64 * 1024 * 1024,
    )
    lineage = {}
    for raw_row in lineage_raw.splitlines():
        item = _strict(raw_row)
        lineage[item["id"]] = item
    selected: dict[str, list[dict[str, str]]] = {"train": [], "validation": []}
    origins: list[dict[str, Any]] = []
    audit: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    used: set[str] = set()
    for split, examples in (("train", dataset.train), ("validation", dataset.validation)):
        for example in examples:
            ident = example["id"]
            token = by_id[ident]
            row = lineage[ident]
            if (
                token["split"] != split
                or token["language"] != example["language"]
                or token["prompt_sha256"] != _sha(example["prompt"].encode())
                or token["completion_sha256"] != _sha(example["completion"].encode())
            ):
                raise ValueError("token/example binding mismatch")
            reason = _eligible(row, sources.get(row["repository"]))
            if token["total_tokens"] > max_length:
                reason = reason or "CONTEXT_OVERFLOW_NO_TRUNCATION"
            if reason:
                audit.append(
                    {
                        "id": ident,
                        "source": row["repository"],
                        "split": split,
                        "reason": reason,
                        "total_tokens": token["total_tokens"],
                    }
                )
                counts[f"excluded/{reason}/{split}"] += 1
                continue
            selected[split].append(example)
            origins.append(
                {**row, "research_split": split, "measured_total_tokens": token["total_tokens"]}
            )
            used.add(row["repository"])
            counts[f"selected/{row['track']}/{split}"] += 1
    if min(len(rows) for rows in selected.values()) < 2:
        raise ValueError("not enough eligible research examples")
    contents = {name: b"".join(_encode(r) for r in rows) for name, rows in selected.items()}
    if any(len(raw) > 16 * 1024 * 1024 for raw in contents.values()):
        raise ValueError("research split exceeds reader bounds")
    provenance_raw = b"".join(_encode(r) for r in origins)
    if len(provenance_raw) > 64 * 1024 * 1024:
        raise ValueError("research provenance exceeds bounds")
    original_manifest = _strict(_pinned(candidate, candidate_sha256, limit=1024 * 1024))
    receipt = {
        "schema_version": "1.0.0",
        "source_candidate_sha256": candidate_sha256,
        "holdout_kind": RESERVE_KIND,
        "provenance_sha256": _sha(provenance_raw),
        "token_inventory_sha256": token_inventory_sha256,
        "source_policy_sha256": policy_sha256,
        "max_length": max_length,
        "overflow_policy": "EXCLUDE_KEEP_ORIGINAL_NO_TRUNCATION",
        "counts": dict(counts),
        "used_repositories": sorted(used),
        "reserve_opened": False,
        "independent_gold_verified": False,
        "source_rights_independently_verified": False,
    }
    receipt_raw = _encode(receipt)
    splits = {
        name: {
            "file": f"{name}.jsonl",
            "sha256": _sha(contents[name]),
            "group_ids": sorted({r["group_id"] for r in rows}),
        }
        for name, rows in selected.items()
    }
    splits["holdout"] = original_manifest["splits"]["holdout"]
    manifest = {
        "schema_version": "2.1.0",
        "dataset_role": ROLE,
        "source_rights": {
            "origin": ROLE,
            "purpose": PURPOSE,
            "basis": BASIS,
            "commercial_use_authorized": False,
            "redistribution_authorized": False,
            "independently_verified": False,
        },
        "splits": splits,
        "preparation": {"file": "preparation.json", "sha256": _sha(receipt_raw)},
    }
    raw_manifest = _encode(manifest)
    if len(raw_manifest) > 1024 * 1024 or len(receipt_raw) > 128 * 1024:
        raise ValueError("research metadata exceeds reader bounds")
    output.mkdir(parents=True, mode=0o700)
    for name, raw in contents.items():
        (output / f"{name}.jsonl").write_bytes(raw)
    (output / "provenance.jsonl").write_bytes(provenance_raw)
    (output / "preparation.json").write_bytes(receipt_raw)
    (output / "source-policy.json").write_bytes(
        _pinned(policy_path, policy_sha256, limit=64 * 1024)
    )
    (output / "tokens.json").write_bytes(_pinned(token_inventory, token_inventory_sha256))
    card_folder = output / "evidence"
    card_folder.mkdir(mode=0o700)
    for name, raw in cards.items():
        _relative(card_folder, name).write_bytes(raw)
    (output / "excluded.jsonl").write_bytes(b"".join(_encode(r) for r in audit))
    (output / "manifest.json").write_bytes(raw_manifest)
    return {
        "status": "RESEARCH_SUBSET_PREPARED",
        "manifest_sha256": _sha(raw_manifest),
        "train": len(selected["train"]),
        "validation": len(selected["validation"]),
        "max_length": max_length,
        "counts": dict(counts),
        "source_basis": BASIS,
        "reserve_opened": False,
        "gradient_updates_observed": 0,
    }


def load_research_dataset(
    path: Path, digest: str, *, owner_authorized: bool = False
) -> TrainingDataset:
    if owner_authorized is not True:
        raise ValueError("research data requires explicit operator authorization")
    manifest = _strict(_pinned(path, digest, limit=1024 * 1024))
    if (
        set(manifest)
        != {"schema_version", "dataset_role", "source_rights", "splits", "preparation"}
        or manifest.get("schema_version") != "2.1.0"
        or manifest.get("dataset_role") != ROLE
        or manifest.get("source_rights")
        != {
            "origin": ROLE,
            "purpose": PURPOSE,
            "basis": BASIS,
            "commercial_use_authorized": False,
            "redistribution_authorized": False,
            "independently_verified": False,
        }
    ):
        raise ValueError("invalid research scope")
    prep = manifest.get("preparation")
    if (
        not isinstance(prep, dict)
        or set(prep) != {"file", "sha256"}
        or prep["file"] != "preparation.json"
    ):
        raise ValueError("invalid research receipt")
    receipt = _strict(
        _pinned(_relative(path.parent, "preparation.json"), prep["sha256"], limit=128 * 1024)
    )
    if (
        set(receipt)
        != {
            "schema_version",
            "source_candidate_sha256",
            "holdout_kind",
            "provenance_sha256",
            "token_inventory_sha256",
            "source_policy_sha256",
            "max_length",
            "overflow_policy",
            "counts",
            "used_repositories",
            "reserve_opened",
            "independent_gold_verified",
            "source_rights_independently_verified",
        }
        or receipt.get("schema_version") != "1.0.0"
    ):
        raise ValueError("invalid research receipt schema")
    if (
        receipt.get("overflow_policy") != "EXCLUDE_KEEP_ORIGINAL_NO_TRUNCATION"
        or type(receipt.get("max_length")) is not int
        or not 64 <= receipt["max_length"] <= 1024
        or receipt.get("holdout_kind") != RESERVE_KIND
        or receipt.get("independent_gold_verified") is not False
        or receipt.get("source_rights_independently_verified") is not False
        or receipt.get("reserve_opened") is not False
    ):
        raise ValueError("invalid context/reserve policy")
    policy, _ = read_source_policy(
        path.parent / "source-policy.json",
        receipt.get("source_policy_sha256"),
        path.parent / "evidence",
    )
    # Reuse the established group/row/provenance checks without changing original manifest bytes.
    adapted = {
        **manifest,
        "schema_version": "2.0.0",
        "dataset_role": "EXTERNAL_CANDIDATE",
        "source_rights": {
            "origin": "EXTERNAL_CANDIDATE",
            "license": "PER_SOURCE_DECLARATIONS_REVIEW_REQUIRED",
            "training_permitted": False,
            "owner_attestation": False,
        },
    }
    adapted_receipt = {**receipt, "training_authorized": False}
    # The common reader below receives parsed objects; it independently binds their file hashes.
    data = validate_external_partitions(path, adapted, adapted_receipt, digest)
    sources = {r["repository"]: r for r in policy["sources"]}
    provenance = _pinned(
        _relative(path.parent, "provenance.jsonl"),
        receipt.get("provenance_sha256"),
        limit=64 * 1024 * 1024,
    )
    tokens = _strict(
        _pinned(_relative(path.parent, "tokens.json"), receipt.get("token_inventory_sha256"))
    )
    by_id = _token_index(tokens, receipt["source_candidate_sha256"])
    examples = {r["id"]: r for r in data.train + data.validation}
    for raw in provenance.splitlines():
        row = _strict(raw)
        example = examples[row["id"]]
        token = by_id.get(row["id"])
        if _eligible(row, sources.get(row["repository"])):
            raise ValueError("research source not eligible under pinned policy")
        if (
            not isinstance(token, dict)
            or token.get("split") != row["research_split"]
            or token.get("language") != example["language"]
            or token.get("prompt_sha256") != _sha(example["prompt"].encode())
            or token.get("completion_sha256") != _sha(example["completion"].encode())
            or type(token.get("total_tokens")) is not int
            or not 1 <= token["total_tokens"] <= receipt["max_length"]
        ):
            raise ValueError("research token budget mismatch")
    rights = {
        **manifest["source_rights"],
        "max_length": receipt["max_length"],
        "source_policy_sha256": receipt["source_policy_sha256"],
        "operator_authorized": True,
    }
    return TrainingDataset(
        ROLE,
        digest,
        data.train_sha256,
        data.validation_sha256,
        data.holdout_sha256,
        data.train,
        data.validation,
        rights,
    )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Prepare source-declared noncommercial research data")
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--candidate-sha256", required=True)
    p.add_argument("--tokens", type=Path, required=True)
    p.add_argument("--tokens-sha256", required=True)
    p.add_argument("--policy", type=Path, required=True)
    p.add_argument("--policy-sha256", required=True)
    p.add_argument("--evidence", type=Path, required=True)
    p.add_argument("--max-length", type=int, default=1024)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        result = prepare_research(
            a.candidate,
            candidate_sha256=a.candidate_sha256,
            token_inventory=a.tokens,
            token_inventory_sha256=a.tokens_sha256,
            policy_path=a.policy,
            policy_sha256=a.policy_sha256,
            evidence=a.evidence,
            max_length=a.max_length,
            output=a.output,
        )
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"AWF_ERROR [RESEARCH_DATA_FAILED] {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
