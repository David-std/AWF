"""Synthetic external-pilot contracts; these fixtures establish no corpus rights or gold."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from awf.training.external_corpus import (
    RESERVE_KIND,
    _relative,
    _strict,
    load_plan,
    prepare_mix,
    read_curation,
)
from awf.training.manifest import load_training_dataset
from awf.training.runner import load_profile, run_training
from awf.training.runner import main as training_main

PROFILE = Path(__file__).resolve().parents[2] / "config/training/local_lora_0_5b.json"


def write(path: Path, data: object) -> str:
    raw = (json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture(tmp_path: Path) -> tuple[Path, str, Path]:
    root = tmp_path / "curation"
    candidates = {"train": [], "validation": []}
    lineage = []
    for i in range(16):
        split = "train" if i < 12 else "validation"
        original = f"This fictional original passage describes the observation item{i} in a selected population."
        target = f"The observation item{i} is described in this fictional passage for a selected population."
        prompt = f"Revise without changing claims.\n\n{original}"
        ident = f"example_{i}"
        group = f"group_{i // 2}"
        sample = {
            "id": ident,
            "group_id": group,
            "language": "en",
            "prompt": prompt,
            "completion": target,
        }
        candidates[split].append(sample)
        lineage.append(
            {
                "id": ident,
                "group_id": group,
                "language": "en",
                "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                "completion_sha256": hashlib.sha256(target.encode()).hexdigest(),
                "input_normalized_sha256": hashlib.sha256(original.casefold().encode()).hexdigest(),
                "completion_normalized_sha256": hashlib.sha256(
                    target.casefold().encode()
                ).hexdigest(),
                "input": original,
                "operation": "fluency",
                "assigned_split": split,
                "repository": "fictional/revisions",
                "revision": "a" * 40,
                "source_file_sha256": hashlib.sha256(
                    b"fictional source for synthetic test only"
                ).hexdigest(),
                "terms_bucket": "declared_apache",
                "document_group": f"doc_{i // 2}",
                "curation_status": "MECHANICALLY_FILTERED_CANDIDATE",
            }
        )
    files = []
    for split, rows in candidates.items():
        path = root / f"candidates/declared_apache-en-{split}-001.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        files.append(
            {
                "path": path.relative_to(root).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": digest(path),
            }
        )
    path = root / "lineage/provenance-001.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in lineage), encoding="utf-8")
    files.append(
        {
            "path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        }
    )
    manifest = root / "manifest.json"
    pin = write(
        manifest,
        {"schema_version": "awf-curation-0.1.0", "files": files, "training_authorized": False},
    )
    plan = tmp_path / "plan.json"
    write(
        plan,
        {
            "schema_version": "1.0.0",
            "seed": "synthetic-test-seed",
            "tracks": [
                {
                    "id": "editing_en",
                    "language": "en",
                    "terms_bucket": "declared_apache",
                    "repositories": ["fictional/revisions"],
                    "purpose": "GENERAL_EDITING_SUPPORT",
                    "quotas": {"train": 4, "validation": 2, "holdout": 2},
                }
            ],
        },
    )
    return manifest, pin, plan


def prepare(tmp_path: Path) -> tuple[Path, str]:
    manifest, pin, plan = fixture(tmp_path)
    output = tmp_path / "pilot"
    result = prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=output)
    return output / "manifest.json", result["manifest_sha256"]


def load(path: Path, pin: str):
    return load_training_dataset(
        path,
        expected_sha256=pin,
        allow_synthetic_smoke=False,
        owner_authorized=False,
        allow_external_candidates=True,
    )


def test_pilot_is_deterministic_and_partitions_are_group_disjoint(tmp_path: Path) -> None:
    manifest, pin, plan = fixture(tmp_path)
    a = prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=tmp_path / "a")
    b = prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=tmp_path / "b")
    assert a == b
    assert a["holdout_kind"] == RESERVE_KIND
    obj = json.loads((tmp_path / "a/manifest.json").read_text())
    groups = [set(s["group_ids"]) for s in obj["splits"].values()]
    assert all(not groups[i] & groups[j] for i in range(3) for j in range(i))
    data = load(tmp_path / "a/manifest.json", a["manifest_sha256"])
    assert (len(data.train), len(data.validation)) == (4, 2)
    assert data.independently_reviewed is False


def test_holdout_and_its_provenance_are_never_opened_by_training_loader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest, pin = prepare(tmp_path)
    original_open = Path.open

    def guarded(self: Path, *args, **kwargs):
        if "evaluation-only" in self.parts:
            raise AssertionError("training reader opened reserved data")
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    data = load(manifest, pin)
    assert len(data.train) == 4
    # Development lineage is bound, but contains no held-out record or text.
    rows = [
        json.loads(line) for line in (manifest.parent / "provenance.jsonl").read_text().splitlines()
    ]
    assert {r["pilot_split"] for r in rows} == {"train", "validation"}


def test_external_requires_separate_opt_in(tmp_path: Path) -> None:
    manifest, pin = prepare(tmp_path)
    with pytest.raises(ValueError, match="explicit opt-in"):
        load_training_dataset(
            manifest, expected_sha256=pin, allow_synthetic_smoke=True, owner_authorized=True
        )


def test_candidate_cannot_execute_even_with_owner_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest, pin = prepare(tmp_path)
    data = load(manifest, pin)

    def no_import(_):
        raise AssertionError("ML imported before candidate execution gate")

    monkeypatch.setattr("awf.training.runner.importlib.import_module", no_import)
    with pytest.raises(ValueError, match="does not authorize"):
        run_training(data, load_profile(PROFILE), workspace=tmp_path / "runs", execute=True)
    assert not (tmp_path / "runs").exists()


def test_cli_preflight_reports_candidate_not_owner_attestation(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    manifest, pin = prepare(tmp_path)
    assert (
        training_main(
            [
                "--manifest",
                str(manifest),
                "--manifest-sha256",
                pin,
                "--profile",
                str(PROFILE),
                "--allow-external-candidates",
            ]
        )
        == 0
    )
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "PREFLIGHT_ONLY"
    assert result["training_authorization_basis"] == "EXTERNAL_CANDIDATE_NOT_AUTHORIZED"
    assert result["holdout_opened"] is False


def test_input_hash_tamper_never_creates_output(tmp_path: Path) -> None:
    manifest, pin, plan = fixture(tmp_path)
    next((manifest.parent / "candidates").glob("*train*")).write_text("{}\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=tmp_path / "failed")
    assert not (tmp_path / "failed").exists()


def test_source_manifest_pin_required(tmp_path: Path) -> None:
    manifest, _, plan = fixture(tmp_path)
    with pytest.raises(ValueError, match="hash mismatch"):
        prepare_mix(manifest, curation_sha256="0" * 64, plan_path=plan, output=tmp_path / "failed")


def test_plan_shortage_fails_without_partial_output(tmp_path: Path) -> None:
    manifest, pin, plan = fixture(tmp_path)
    obj = json.loads(plan.read_text())
    obj["tracks"][0]["quotas"]["train"] = 100
    write(plan, obj)
    with pytest.raises(ValueError, match="not enough"):
        prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=tmp_path / "failed")
    assert not (tmp_path / "failed").exists()


def test_output_never_overwrites_existing_result(tmp_path: Path) -> None:
    manifest, pin, plan = fixture(tmp_path)
    output = tmp_path / "exists"
    output.mkdir()
    (output / "keep").write_text("preserve")
    with pytest.raises(ValueError, match="must not exist"):
        prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=output)
    assert (output / "keep").read_text() == "preserve"


@pytest.mark.parametrize(
    "path",
    ["../outside", "/absolute", "lineage/../../elsewhere", "a\\b", "C:/absolute", "C:relative"],
)
def test_traversal_rejected(tmp_path: Path, path: str) -> None:
    with pytest.raises(ValueError, match="unsafe"):
        _relative(tmp_path, path)


def test_symlink_directory_rejected(tmp_path: Path) -> None:
    target = tmp_path / "real"
    target.mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks unavailable")
    with pytest.raises(ValueError, match="symlink"):
        _relative(tmp_path, "link/file")


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b'{"a":NaN}', b"[]"])
def test_strict_json_rejects_ambiguous_metadata(raw: bytes) -> None:
    with pytest.raises(ValueError):
        _strict(raw)


def test_boolean_quota_rejected(tmp_path: Path) -> None:
    _, _, plan = fixture(tmp_path)
    obj = json.loads(plan.read_text())
    obj["tracks"][0]["quotas"]["train"] = True
    write(plan, obj)
    with pytest.raises(ValueError, match="bounded integers"):
        load_plan(plan)


def test_mutated_training_split_rejected(tmp_path: Path) -> None:
    manifest, pin = prepare(tmp_path)
    (manifest.parent / "train.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        load(manifest, pin)


def test_candidate_cannot_claim_rights_by_metadata_toggle(tmp_path: Path) -> None:
    manifest, _ = prepare(tmp_path)
    obj = json.loads(manifest.read_text())
    obj["source_rights"]["training_permitted"] = True
    pin = write(manifest, obj)
    with pytest.raises(ValueError, match="self-authorize"):
        load(manifest, pin)


def test_development_provenance_tamper_rejected(tmp_path: Path) -> None:
    manifest, pin = prepare(tmp_path)
    (manifest.parent / "provenance.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="hash mismatch"):
        load(manifest, pin)


def test_duplicate_artifact_paths_rejected(tmp_path: Path) -> None:
    manifest, _, _ = fixture(tmp_path)
    obj = json.loads(manifest.read_text())
    obj["files"].append(obj["files"][0])
    pin = write(manifest, obj)
    with pytest.raises(ValueError, match="repeated artifact"):
        read_curation(manifest, expected_sha256=pin)


def test_duplicate_json_keys_in_train_rejected_even_if_hashes_are_rebound(tmp_path: Path) -> None:
    manifest, _ = prepare(tmp_path)
    train = manifest.parent / "train.jsonl"
    raw = train.read_bytes()
    # Inject an ambiguous duplicate without changing the effective parsed value.
    row = json.loads(raw.splitlines()[0])
    marker = ('"id": ' + json.dumps(row["id"])).encode()
    injected = raw.replace(marker, marker + b", " + marker, 1)
    train.write_bytes(injected)
    obj = json.loads(manifest.read_text())
    obj["splits"]["train"]["sha256"] = digest(train)
    pin = write(manifest, obj)
    with pytest.raises(ValueError, match="duplicate JSON key"):
        load(manifest, pin)


def test_one_example_partition_rejected_before_writing(tmp_path: Path) -> None:
    manifest, pin, plan = fixture(tmp_path)
    obj = json.loads(plan.read_text())
    obj["tracks"][0]["quotas"]["train"] = 1
    write(plan, obj)
    with pytest.raises(ValueError, match="partition count"):
        prepare_mix(manifest, curation_sha256=pin, plan_path=plan, output=tmp_path / "bad")
    assert not (tmp_path / "bad").exists()
