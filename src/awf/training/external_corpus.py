"""Prepare a bounded external-corpus pilot without training or claiming independent gold.

Input is the separately pinned private curation bundle. Source terms and objective
tracks remain explicit. A reserved partition is previously curated material, not
an independent, unseen academic benchmark. No ML library is imported.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any

from awf.training.manifest import (
    IDENTIFIER,
    SHA256,
    TrainingDataset,
    _validate_split,
)

ROLE = "EXTERNAL_CANDIDATE"
RESERVE_KIND = "PREVIOUSLY_CURATED_GROUP_RESERVE_NOT_INDEPENDENT_GOLD"
_MAX_FILE = 16 * 1024 * 1024
_MAX_ROWS = 250_000
_ROW_FIELDS = {"id", "group_id", "language", "prompt", "completion"}


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _encode(obj: object) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def _strict(raw: bytes) -> dict[str, Any]:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def constant(_: str) -> None:
        raise ValueError("non-finite JSON number")

    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    if not isinstance(obj, dict):
        raise ValueError("expected JSON object")
    return obj


def _read(path: Path, *, limit: int = _MAX_FILE) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular non-symlink file")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if not raw or len(raw) > limit:
        raise ValueError("file outside size bounds")
    return raw


def _pinned(path: Path, expected: object, *, limit: int = _MAX_FILE) -> bytes:
    if not isinstance(expected, str) or SHA256.fullmatch(expected) is None:
        raise ValueError("external SHA-256 pin required")
    raw = _read(path, limit=limit)
    if _sha(raw) != expected:
        raise ValueError("content hash mismatch")
    return raw


def _relative(root: Path, name: str) -> Path:
    if not isinstance(name, str) or "\\" in name:
        raise ValueError("unsafe relative path")
    parts = PurePosixPath(name)
    if parts.is_absolute() or not parts.parts or any(p in {".", ".."} for p in parts.parts):
        raise ValueError("unsafe relative path")
    if any(re.fullmatch(r"[A-Za-z0-9_.-]+", part) is None for part in parts.parts):
        raise ValueError("unsafe relative path component")
    if any(parent.is_symlink() for parent in (root, *root.parents)):
        raise ValueError("symlink root ancestor")
    result = root
    for part in parts.parts:
        result = result / part
        if result.is_symlink():
            raise ValueError("symlink in relative path")
    return result


def _sample(row: dict[str, Any]) -> dict[str, str]:
    if set(row) != _ROW_FIELDS or any(not isinstance(v, str) or not v for v in row.values()):
        raise ValueError("invalid training sample fields")
    if (
        IDENTIFIER.fullmatch(row["id"]) is None
        or IDENTIFIER.fullmatch(row["group_id"]) is None
        or row["language"] not in {"en", "es"}
        or max(len(row["prompt"]), len(row["completion"])) > 16_384
    ):
        raise ValueError("invalid training sample value")
    return row


def read_curation(
    manifest_path: Path, *, expected_sha256: str
) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, Any]]]:
    """Bind every candidate to private source lineage, without importing audit/gold text."""
    manifest = _strict(_pinned(manifest_path, expected_sha256, limit=1024 * 1024))
    if manifest.get("schema_version") != "awf-curation-0.1.0":
        raise ValueError("unsupported curation schema")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries or len(entries) > 512:
        raise ValueError("invalid curation inventory")
    root = manifest_path.parent
    names: set[str] = set()
    examples: dict[str, dict[str, str]] = {}
    provenance: dict[str, dict[str, Any]] = {}
    for item in entries:
        if not isinstance(item, dict) or set(item) != {"path", "bytes", "sha256"}:
            raise ValueError("invalid artifact descriptor")
        name = item["path"]
        path = _relative(root, name)
        if name in names:
            raise ValueError("repeated artifact path")
        names.add(name)
        if not name.startswith(("candidates/", "lineage/")):
            continue
        if not name.endswith(".jsonl"):
            raise ValueError("unrecognized data artifact")
        raw = _pinned(path, item["sha256"])
        if type(item["bytes"]) is not int or len(raw) != item["bytes"]:
            raise ValueError("artifact size mismatch")
        for line in raw.splitlines():
            row = _strict(line)
            if name.startswith("candidates/"):
                sample = _sample(row)
                if sample["id"] in examples:
                    raise ValueError("duplicate sample ID")
                file_split = "validation" if "-validation-" in name else "train"
                if not re.search(r"-(train|validation)-\d+\.jsonl$", name):
                    raise ValueError("candidate filename has no recognized split")
                examples[sample["id"]] = sample
                # Compare the filename split when the matching lineage is available below.
                examples[sample["id"]] = {**sample, "_file_split": file_split}
            else:
                ident = row.get("id")
                if not isinstance(ident, str) or ident in provenance:
                    raise ValueError("invalid or repeated provenance ID")
                provenance[ident] = row
            if max(len(examples), len(provenance)) > _MAX_ROWS:
                raise ValueError("corpus exceeds row limit")
    if not examples or set(examples) != set(provenance):
        raise ValueError("candidate and provenance inventories differ")
    group_splits: dict[str, str] = {}
    text_splits: dict[str, str] = {}
    document_groups: dict[str, str] = {}
    for ident, example in examples.items():
        row = provenance[ident]
        split = row.get("assigned_split")
        if split not in {"train", "validation"} or split != example.pop("_file_split"):
            raise ValueError("invalid or inconsistent source split")
        if row.get("group_id") != example["group_id"] or row.get("language") != example["language"]:
            raise ValueError("provenance group or language mismatch")
        if (
            row.get("prompt_sha256") != _sha(example["prompt"].encode())
            or row.get("completion_sha256") != _sha(example["completion"].encode())
            or row.get("operation") == "meaning-changed"
            or row.get("curation_status") != "MECHANICALLY_FILTERED_CANDIDATE"
        ):
            raise ValueError("invalid candidate provenance binding")
        for field in ("repository", "revision", "source_file_sha256", "terms_bucket"):
            if not isinstance(row.get(field), str) or not row[field]:
                raise ValueError("missing source provenance")
        if not re.fullmatch(r"[a-f0-9]{40}", row["revision"]):
            raise ValueError("source revision must be immutable")
        if SHA256.fullmatch(row["source_file_sha256"]) is None:
            raise ValueError("source file digest required")
        original = row.get("input")
        if not isinstance(original, str) or not example["prompt"].endswith("\n\n" + original):
            raise ValueError("original text not bound to prompt")
        group = example["group_id"]
        origins = row.get("duplicate_origins", [])
        if not isinstance(origins, list) or any(not isinstance(d, dict) for d in origins):
            raise ValueError("invalid duplicate provenance")
        documents = [row.get("document_group")] + [d.get("document_group") for d in origins]
        for document in documents:
            if document is not None:
                if (
                    not isinstance(document, str)
                    or document_groups.setdefault(document, group) != group
                ):
                    raise ValueError("known source document not grouped")
        if group_splits.setdefault(group, split) != split:
            raise ValueError("source group leakage")
        for field, text in (
            ("input_normalized_sha256", original),
            ("completion_normalized_sha256", example["completion"]),
        ):
            value = row.get(field)
            normalized = " ".join(unicodedata.normalize("NFKC", text).casefold().split())
            if value != _sha(normalized.encode()):
                raise ValueError("normalized digest not bound to text")
            if not isinstance(value, str) or SHA256.fullmatch(value) is None:
                raise ValueError("normalized content digest required")
            if text_splits.setdefault(value, split) != split:
                raise ValueError("source text leakage")
    return examples, provenance


def load_plan(path: Path) -> dict[str, Any]:
    plan = _strict(_read(path, limit=32_768))
    if set(plan) != {"schema_version", "seed", "tracks"} or plan["schema_version"] != "1.0.0":
        raise ValueError("invalid mix plan")
    if not isinstance(plan["seed"], str) or not 1 <= len(plan["seed"]) <= 100:
        raise ValueError("invalid plan seed")
    if not isinstance(plan["tracks"], list) or not 1 <= len(plan["tracks"]) <= 10:
        raise ValueError("invalid plan tracks")
    names: set[str] = set()
    for track in plan["tracks"]:
        if not isinstance(track, dict) or set(track) != {
            "id",
            "language",
            "terms_bucket",
            "repositories",
            "purpose",
            "quotas",
        }:
            raise ValueError("invalid track")
        ident = track["id"]
        if not isinstance(ident, str) or IDENTIFIER.fullmatch(ident) is None or ident in names:
            raise ValueError("invalid or repeated track ID")
        names.add(ident)
        if track["language"] not in {"en", "es"} or track["purpose"] not in {
            "GENERAL_EDITING_SUPPORT",
            "AI_TO_EXPERT_REVISION",
        }:
            raise ValueError("unsupported language or objective")
        if track["terms_bucket"] not in {
            "declared_apache",
            "noncommercial_review",
            "mixed_terms_review",
        }:
            raise ValueError("unknown terms bucket")
        if (
            not isinstance(track["repositories"], list)
            or not track["repositories"]
            or any(
                not isinstance(r, str) or not re.fullmatch(r"[\w.-]+/[\w.-]+", r)
                for r in track["repositories"]
            )
        ):
            raise ValueError("invalid source allowlist")
        quotas = track["quotas"]
        if not isinstance(quotas, dict) or set(quotas) != {"train", "validation", "holdout"}:
            raise ValueError("invalid quotas")
        if any(type(q) is not int or not 1 <= q <= 20_000 for q in quotas.values()):
            raise ValueError("quotas must be positive bounded integers")
    return plan


def _choose(
    examples: dict[str, dict[str, str]], provenance: dict[str, dict[str, Any]], plan: dict[str, Any]
) -> dict[str, list[tuple[str, str]]]:
    """Reserve complete known groups first; quotas count rows, not oversampling."""
    pools: dict[str, list[str]] = {t["id"]: [] for t in plan["tracks"]}
    for ident, row in provenance.items():
        matches = [
            t
            for t in plan["tracks"]
            if row["language"] == t["language"]
            and row["terms_bucket"] == t["terms_bucket"]
            and row["repository"] in t["repositories"]
        ]
        if len(matches) > 1:
            raise ValueError("overlapping plan tracks")
        if matches:
            pools[matches[0]["id"]].append(ident)
    seed = plan["seed"]
    for pool in pools.values():
        pool.sort(key=lambda ident: _sha(f"{seed}|{examples[ident]['group_id']}|{ident}".encode()))
    selected: dict[str, list[tuple[str, str]]] = {s: [] for s in ("train", "validation", "holdout")}
    reserved: set[str] = set()
    for track in plan["tracks"]:
        ids = [i for i in pools[track["id"]] if provenance[i]["assigned_split"] == "train"]
        n = track["quotas"]["holdout"]
        if len(ids) < n:
            raise ValueError("not enough records for reserved partition")
        for ident in ids[:n]:
            reserved.add(examples[ident]["group_id"])
            selected["holdout"].append((ident, track["id"]))
    for track in plan["tracks"]:
        for split in ("train", "validation"):
            ids = [
                i
                for i in pools[track["id"]]
                if provenance[i]["assigned_split"] == split
                and examples[i]["group_id"] not in reserved
            ]
            n = track["quotas"][split]
            if len(ids) < n:
                raise ValueError(f"not enough records in track {track['id']} for {split}")
            selected[split].extend((i, track["id"]) for i in ids[:n])
    return selected


def prepare_mix(
    curation: Path, *, curation_sha256: str, plan_path: Path, output: Path
) -> dict[str, Any]:
    """Write a new private pilot; never overwrite inputs or run an ML model."""
    if output.exists() or output.is_symlink():
        raise ValueError("output must not exist")
    for parent in output.parents:
        if parent.is_symlink():
            raise ValueError("symlink output ancestor")
    examples, provenance = read_curation(curation, expected_sha256=curation_sha256)
    plan = load_plan(plan_path)
    chosen = _choose(examples, provenance, plan)
    split_bytes: dict[str, bytes] = {}
    split_groups: dict[str, set[str]] = {}
    all_ids: set[str] = set()
    all_texts: dict[str, str] = {}
    track_counts: Counter[str] = Counter()
    for split, selected in chosen.items():
        if not 2 <= len(selected) <= 50_000:
            raise ValueError("pilot partition count outside training reader bounds")
        split_groups[split] = set()
        for ident, track in selected:
            if ident in all_ids:
                raise ValueError("sample reused across pilot partitions")
            all_ids.add(ident)
            split_groups[split].add(examples[ident]["group_id"])
            for field in ("input_normalized_sha256", "completion_normalized_sha256"):
                value = provenance[ident][field]
                if all_texts.setdefault(value, split) != split:
                    raise ValueError("text reused across pilot partitions")
            track_counts[f"{track}/{split}"] += 1
        split_bytes[split] = b"".join(_encode(examples[i]) for i, _ in selected)
        if not split_bytes[split] or len(split_bytes[split]) > _MAX_FILE:
            raise ValueError("pilot split exceeds existing training reader bounds")
    if any(
        split_groups[a] & split_groups[b]
        for a, b in (("train", "validation"), ("train", "holdout"), ("validation", "holdout"))
    ):
        raise ValueError("pilot group leakage")
    lineage = b"".join(
        _encode({**provenance[i], "pilot_split": split, "track": track})
        for split, items in chosen.items()
        if split != "holdout"
        for i, track in items
    )
    reserve_lineage = b"".join(
        _encode({**provenance[i], "pilot_split": "holdout", "track": track})
        for i, track in chosen["holdout"]
    )
    if len(lineage) > 64 * 1024 * 1024:
        raise ValueError("pilot lineage exceeds bounds")
    receipt = {
        "schema_version": "1.0.0",
        "curation_manifest_sha256": curation_sha256,
        "plan": plan,
        "plan_sha256": _sha(_encode(plan)),
        "source_manifest_sha256": _sha(_read(curation, limit=1024 * 1024)),
        "provenance_sha256": _sha(lineage),
        "holdout_provenance_sha256": _sha(reserve_lineage),
        "track_counts": dict(track_counts),
        "holdout_kind": RESERVE_KIND,
        "independent_gold_verified": False,
        "semantic_equivalence_verified": False,
        "english_to_spanish_transfer_verified": False,
        "automatic_translation_used": False,
        "training_authorized": False,
    }
    receipt_raw = _encode(receipt)
    descriptors = {
        split: {
            "file": f"{split}.jsonl" if split != "holdout" else "SEALED_NOT_READ",
            "sha256": _sha(raw),
            "group_ids": sorted(split_groups[split]),
        }
        for split, raw in split_bytes.items()
    }
    manifest = {
        "schema_version": "2.0.0",
        "dataset_role": ROLE,
        "source_rights": {
            "origin": ROLE,
            "license": "PER_SOURCE_DECLARATIONS_REVIEW_REQUIRED",
            "training_permitted": False,
            "owner_attestation": False,
        },
        "splits": descriptors,
        "preparation": {"file": "preparation.json", "sha256": _sha(receipt_raw)},
    }
    manifest_raw = _encode(manifest)
    if len(manifest_raw) > 1024 * 1024 or len(receipt_raw) > 128 * 1024:
        raise ValueError("pilot metadata exceeds reader bounds")
    # Validate everything before creating the destination; failures never remove old results.
    output.mkdir(parents=True, mode=0o700)
    try:
        for split in ("train", "validation"):
            (output / f"{split}.jsonl").write_bytes(split_bytes[split])
        reserve = output / "evaluation-only"
        reserve.mkdir(mode=0o700)
        (reserve / "holdout.jsonl").write_bytes(split_bytes["holdout"])
        (reserve / "provenance.jsonl").write_bytes(reserve_lineage)
        (output / "provenance.jsonl").write_bytes(lineage)
        (output / "preparation.json").write_bytes(receipt_raw)
        (output / "manifest.json").write_bytes(manifest_raw)
    except OSError:
        # Retain partial bytes for diagnosis, with no manifest considered accepted by caller.
        raise
    return {
        "status": "EXTERNAL_CANDIDATE_PREPARED",
        "manifest_sha256": _sha(manifest_raw),
        "track_counts": dict(track_counts),
        "holdout_kind": RESERVE_KIND,
        "training_authorized": False,
        "gradient_updates_observed": 0,
    }


def load_external_dataset(
    manifest_path: Path, manifest: dict[str, Any], digest: str
) -> TrainingDataset:
    """Load only development partitions of an explicitly opted-in external candidate."""
    manifest = _strict(_pinned(manifest_path, digest, limit=1024 * 1024))
    if set(manifest) != {
        "schema_version",
        "dataset_role",
        "source_rights",
        "splits",
        "preparation",
    }:
        raise ValueError("invalid external manifest fields")
    if manifest["schema_version"] != "2.0.0" or manifest["dataset_role"] != ROLE:
        raise ValueError("invalid external role or schema")
    rights = manifest["source_rights"]
    if rights != {
        "origin": ROLE,
        "license": "PER_SOURCE_DECLARATIONS_REVIEW_REQUIRED",
        "training_permitted": False,
        "owner_attestation": False,
    }:
        raise ValueError("external candidate cannot self-authorize training")
    prep = manifest["preparation"]
    if (
        not isinstance(prep, dict)
        or set(prep) != {"file", "sha256"}
        or prep["file"] != "preparation.json"
    ):
        raise ValueError("invalid preparation descriptor")
    folder = manifest_path.parent
    receipt = _strict(_pinned(_relative(folder, prep["file"]), prep["sha256"], limit=128 * 1024))
    if (
        receipt.get("holdout_kind") != RESERVE_KIND
        or receipt.get("training_authorized") is not False
    ):
        raise ValueError("invalid external preparation claims")
    return validate_external_partitions(manifest_path, manifest, receipt, digest)


def validate_external_partitions(
    manifest_path: Path, manifest: dict[str, Any], receipt: dict[str, Any], digest: str
) -> TrainingDataset:
    """Share bounded development reads and lineage checks; never open reserve data."""
    folder = manifest_path.parent
    provenance_raw = _pinned(
        _relative(folder, "provenance.jsonl"),
        receipt.get("provenance_sha256"),
        limit=64 * 1024 * 1024,
    )
    splits = manifest["splits"]
    if (
        not isinstance(splits, dict)
        or set(splits) != {"train", "validation", "holdout"}
        or any(not isinstance(s, dict) for s in splits.values())
    ):
        raise ValueError("invalid external partition descriptors")
    for split in ("train", "validation"):
        descriptor = splits[split]
        raw = _pinned(_relative(folder, descriptor.get("file")), descriptor.get("sha256"))
        for line in raw.splitlines():
            _sample(_strict(line))
    train, train_sha, a = _validate_split(folder, splits["train"], split="train")
    validation, val_sha, b = _validate_split(folder, splits["validation"], split="validation")
    _, reserve_sha, c = _validate_split(folder, splits["holdout"], split="holdout")
    if a & b or a & c or b & c:
        raise ValueError("external group leakage")
    if len(train) < 2 or len(validation) < 2:
        raise ValueError("external partitions need at least two examples")
    if {r["id"] for r in train} & {r["id"] for r in validation}:
        raise ValueError("external example ID leakage")
    expected = {
        r["id"]: (split, r)
        for split, samples in (("train", train), ("validation", validation))
        for r in samples
    }
    seen: set[str] = set()
    text_splits: dict[str, str] = {}
    for raw_row in provenance_raw.splitlines():
        row = _strict(raw_row)
        ident = row.get("id")
        if not isinstance(ident, str) or ident in seen or ident not in expected:
            raise ValueError("unexpected or duplicate development provenance")
        seen.add(ident)
        split, example = expected[ident]
        if (
            row.get("pilot_split") != split
            or row.get("group_id") != example["group_id"]
            or row.get("language") != example["language"]
            or row.get("prompt_sha256") != _sha(example["prompt"].encode())
            or row.get("completion_sha256") != _sha(example["completion"].encode())
        ):
            raise ValueError("development provenance does not match samples")
        for field, text in (
            ("input_normalized_sha256", row.get("input")),
            ("completion_normalized_sha256", example["completion"]),
        ):
            if not isinstance(text, str):
                raise ValueError("missing original provenance")
            value = _sha(" ".join(unicodedata.normalize("NFKC", text).casefold().split()).encode())
            if row.get(field) != value or text_splits.setdefault(value, split) != split:
                raise ValueError("external normalized content leakage or tamper")
    if seen != set(expected):
        raise ValueError("missing development provenance")
    return TrainingDataset(
        ROLE, digest, train_sha, val_sha, reserve_sha, train, validation, manifest["source_rights"]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Prepare a private external-corpus candidate pilot"
    )
    parser.add_argument("--curation", type=Path, required=True)
    parser.add_argument("--curation-sha256", required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = prepare_mix(
            args.curation,
            curation_sha256=args.curation_sha256,
            plan_path=args.plan,
            output=args.output,
        )
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"AWF_ERROR [EXTERNAL_CORPUS_FAILED] {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
