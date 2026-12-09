"""Synthetic publisher declarations test research mechanics, not real legal authority."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_external_corpus import digest, prepare, write

from awf.training.manifest import load_training_dataset
from awf.training.research_data import _license_in_card, prepare_research
from awf.training.runner import load_profile, run_training
from awf.training.token_budget import enforce_runtime_budget, token_rows, write_token_inventory

PROFILE = Path(__file__).resolve().parents[2] / "config/training/external_research_lora_0_5b.json"


class FakeTokenizer:
    def apply_chat_template(self, conversation, *, tokenize, return_dict, add_generation_prompt):
        assert tokenize is True and return_dict is False
        text = "".join(f"<{m['role']}>{m['content']}</{m['role']}>" for m in conversation)
        if add_generation_prompt:
            text += "<assistant>"
        return [ord(c) for c in text]


def candidate_load(path, pin):
    return load_training_dataset(
        path,
        expected_sha256=pin,
        allow_synthetic_smoke=False,
        owner_authorized=False,
        allow_external_candidates=True,
    )


def research_load(path, pin):
    return load_training_dataset(
        path,
        expected_sha256=pin,
        allow_synthetic_smoke=False,
        owner_authorized=True,
        allow_external_research=True,
    )


def bundle(tmp_path: Path, beemo: bool = False):
    manifest, pin = prepare(tmp_path)
    evidence = tmp_path / "publisher-cards"
    evidence.mkdir()
    repo = "fictional/revisions"
    license_name = "apache-2.0"
    models = []
    if beemo:
        repo = "toloka/beemo"
        license_name = "mit"
        lineage = manifest.parent / "provenance.jsonl"
        rows = [json.loads(line) for line in lineage.read_text().splitlines()]
        for i, row in enumerate(rows):
            row.update(
                repository=repo,
                source="beemo",
                operation="expert_edit",
                extra={"generator": "fictional/restricted" if i == 0 else "fictional/allowed"},
            )
        lineage.write_text("".join(json.dumps(row) + "\n" for row in rows))
        prep = manifest.parent / "preparation.json"
        obj = json.loads(prep.read_text())
        obj["provenance_sha256"] = digest(lineage)
        prep_sha = write(prep, obj)
        obj = json.loads(manifest.read_text())
        obj["preparation"]["sha256"] = prep_sha
        pin = write(manifest, obj)
        model_card = evidence / "generator.md"
        model_card.write_text("---\nlicense: mit\n---\nSynthetic declaration.\n")
        models = [
            {
                "model": "fictional/allowed",
                "revision": "b" * 40,
                "license": "mit",
                "sha256": digest(model_card),
                "card_file": "generator.md",
                "url": f"https://huggingface.co/fictional/allowed/raw/{'b' * 40}/README.md",
            }
        ]
    card = evidence / "dataset.md"
    card.write_text(f"---\nlicense: {license_name}\n---\nSynthetic test evidence.\n")
    source = {
        "repository": repo,
        "revision": "a" * 40,
        "declared_license": license_name,
        "card_file": "dataset.md",
        "card_sha256": digest(card),
        "source_url": f"https://huggingface.co/datasets/{repo}/raw/{'a' * 40}/README.md",
        "allowed_generators": models,
    }
    policy = tmp_path / "policy.json"
    pp = {
        "schema_version": "1.0.0",
        "purpose": "NONCOMMERCIAL_LOCAL_RESEARCH",
        "basis": "SOURCE_PUBLISHED_LICENSE_DECLARATIONS",
        "commercial_use_authorized": False,
        "redistribution_authorized": False,
        "independently_verified": False,
        "sources": [source],
    }
    policy_sha = write(policy, pp)
    tokens = tmp_path / "tokens.json"
    token_sha = write_token_inventory(candidate_load(manifest, pin), FakeTokenizer(), tokens)
    return {
        "candidate": manifest,
        "candidate_sha256": pin,
        "token_inventory": tokens,
        "token_inventory_sha256": token_sha,
        "policy_path": policy,
        "policy_sha256": policy_sha,
        "evidence": evidence,
        "max_length": 1024,
        "output": tmp_path / "research",
    }


def test_research_prepare_load_preflight_and_scope(tmp_path: Path):
    args = bundle(tmp_path)
    r = prepare_research(**args)
    assert (r["train"], r["validation"]) == (4, 2)
    d = research_load(args["output"] / "manifest.json", r["manifest_sha256"])
    assert d.role == "EXTERNAL_RESEARCH" and d.independently_reviewed is False
    result = run_training(d, load_profile(PROFILE), workspace=tmp_path / "no-model", execute=False)
    assert result["status"] == "PREFLIGHT_ONLY"
    assert (
        result["training_authorization_basis"]
        == "OPERATOR_NONCOMMERCIAL_RESEARCH_SOURCE_DECLARATIONS"
    )
    assert result["independent_rights_verified"] is False
    assert result["usage_scope"] == "NONCOMMERCIAL_LOCAL_RESEARCH"
    assert result["commercial_use_authorized"] is False
    assert result["redistribution_authorized"] is False
    assert not (tmp_path / "no-model").exists()


def test_context_overflow_excluded_without_changing_originals(tmp_path: Path):
    args = bundle(tmp_path)
    before = digest(args["candidate"].parent / "train.jsonl")
    tokens = json.loads(args["token_inventory"].read_text())
    tokens["rows"][0].update(total_tokens=1025, prompt_tokens=100, completion_tokens=925)
    args["token_inventory_sha256"] = write(args["token_inventory"], tokens)
    result = prepare_research(**args)
    assert result["train"] == 3 and result["validation"] == 2
    assert result["counts"]["excluded/CONTEXT_OVERFLOW_NO_TRUNCATION/train"] == 1
    assert before == digest(args["candidate"].parent / "train.jsonl")
    rejected = [
        json.loads(line) for line in (args["output"] / "excluded.jsonl").read_text().splitlines()
    ]
    assert rejected[0]["reason"] == "CONTEXT_OVERFLOW_NO_TRUNCATION"


def test_unknown_generator_excluded_not_silently_accepted(tmp_path: Path):
    args = bundle(tmp_path, beemo=True)
    result = prepare_research(**args)
    assert result["train"] == 3
    assert result["counts"]["excluded/GENERATOR_TERMS_NOT_IN_POLICY/train"] == 1
    d = research_load(args["output"] / "manifest.json", result["manifest_sha256"])
    assert len(d.train) == 3


@pytest.mark.parametrize("owner,allow", [(False, False), (False, True), (True, False)])
def test_research_requires_both_explicit_flags(tmp_path: Path, owner: bool, allow: bool):
    args = bundle(tmp_path)
    r = prepare_research(**args)
    with pytest.raises(ValueError, match="opt-in and owner"):
        load_training_dataset(
            args["output"] / "manifest.json",
            expected_sha256=r["manifest_sha256"],
            allow_synthetic_smoke=True,
            owner_authorized=owner,
            allow_external_research=allow,
        )


def test_reserve_never_opened_or_copied(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    args = bundle(tmp_path)
    original = Path.open

    def guard(self, *a, **kw):
        if "evaluation-only" in self.parts:
            raise AssertionError("reserve opened")
        return original(self, *a, **kw)

    monkeypatch.setattr(Path, "open", guard)
    result = prepare_research(**args)
    research_load(args["output"] / "manifest.json", result["manifest_sha256"])
    assert not (args["output"] / "evaluation-only").exists()


def test_research_context_profile_mismatch_rejected_before_ml(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    args = bundle(tmp_path)
    r = prepare_research(**args)
    d = research_load(args["output"] / "manifest.json", r["manifest_sha256"])
    profile = load_profile(PROFILE)
    profile["max_length"] = 256

    def no_import(_):
        raise AssertionError("ML imported")

    monkeypatch.setattr("awf.training.runner.importlib.import_module", no_import)
    with pytest.raises(ValueError, match="context policy"):
        run_training(d, profile, workspace=tmp_path / "runs", execute=True)


def test_runtime_drift_rejected_before_torch_or_weights(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    args = bundle(tmp_path)
    r = prepare_research(**args)
    d = research_load(args["output"] / "manifest.json", r["manifest_sha256"])

    class LongTokenizer(FakeTokenizer):
        def apply_chat_template(self, *a, **kw):
            ids = super().apply_chat_template(*a, **kw)
            return [v for v in ids for _ in range(10)]

    calls = []

    def fake_import(name):
        calls.append(name)
        if name != "transformers":
            raise AssertionError("GPU/model library imported before length check")
        return SimpleNamespace(
            AutoTokenizer=SimpleNamespace(from_pretrained=lambda *a, **kw: LongTokenizer())
        )

    monkeypatch.setattr("awf.training.runner.importlib.import_module", fake_import)
    with pytest.raises(ValueError, match="silent truncation forbidden"):
        run_training(d, load_profile(PROFILE), workspace=tmp_path / "runs", execute=True)
    assert calls == ["transformers"] and not (tmp_path / "runs").exists()


@pytest.mark.parametrize(
    "field", ["commercial_use_authorized", "redistribution_authorized", "independently_verified"]
)
def test_policy_cannot_promote_scope(tmp_path: Path, field: str):
    args = bundle(tmp_path)
    p = json.loads(args["policy_path"].read_text())
    p[field] = True
    args["policy_sha256"] = write(args["policy_path"], p)
    with pytest.raises(ValueError, match="policy scope"):
        prepare_research(**args)
    assert not args["output"].exists()


def test_publisher_evidence_tamper_rejected(tmp_path: Path):
    args = bundle(tmp_path)
    (args["evidence"] / "dataset.md").write_text("tampered")
    with pytest.raises(ValueError, match="hash mismatch"):
        prepare_research(**args)


def test_license_mismatch_even_with_rebound_hash_rejected(tmp_path: Path):
    args = bundle(tmp_path)
    card = args["evidence"] / "dataset.md"
    card.write_text("---\nlicense: unknown\n---\n")
    p = json.loads(args["policy_path"].read_text())
    p["sources"][0]["card_sha256"] = digest(card)
    args["policy_sha256"] = write(args["policy_path"], p)
    with pytest.raises(ValueError, match="license not present"):
        prepare_research(**args)


@pytest.mark.parametrize(
    "raw",
    [
        b"---\nlicense: mit\nlicense: apache-2.0\n---",
        b"---\nlicense:\n- mit\n- other\n---",
        b"license: mit",
    ],
)
def test_ambiguous_or_missing_license_header_rejected(raw: bytes):
    assert not _license_in_card(raw, "mit")


def test_token_inventory_model_pin_and_duplicates_rejected(tmp_path: Path):
    args = bundle(tmp_path)
    p = json.loads(args["token_inventory"].read_text())
    p["model_revision"] = "main"
    args["token_inventory_sha256"] = write(args["token_inventory"], p)
    with pytest.raises(ValueError, match="candidate/model/method"):
        prepare_research(**args)
    p["model_revision"] = "7ae557604adf67be50417f59c2c2f167def9a775"
    p["rows"].append(p["rows"][0])
    args["token_inventory_sha256"] = write(args["token_inventory"], p)
    with pytest.raises(ValueError, match="duplicate token row"):
        prepare_research(**args)


def test_token_inventory_content_binding_rejected(tmp_path: Path):
    args = bundle(tmp_path)
    p = json.loads(args["token_inventory"].read_text())
    p["rows"][0]["completion_sha256"] = "0" * 64
    args["token_inventory_sha256"] = write(args["token_inventory"], p)
    with pytest.raises(ValueError, match="token/example binding"):
        prepare_research(**args)


def test_token_inventory_bool_count_rejected(tmp_path: Path):
    args = bundle(tmp_path)
    p = json.loads(args["token_inventory"].read_text())
    p["rows"][0]["total_tokens"] = True
    args["token_inventory_sha256"] = write(args["token_inventory"], p)
    with pytest.raises(ValueError, match="invalid token counts"):
        prepare_research(**args)


def test_no_overwrite(tmp_path: Path):
    args = bundle(tmp_path)
    prepare_research(**args)
    pin = digest(args["output"] / "manifest.json")
    with pytest.raises(ValueError, match="must not exist"):
        prepare_research(**args)
    assert pin == digest(args["output"] / "manifest.json")


def test_research_loaded_evidence_hash_still_checked(tmp_path: Path):
    args = bundle(tmp_path)
    r = prepare_research(**args)
    (args["output"] / "evidence/dataset.md").write_text("altered")
    with pytest.raises(ValueError, match="hash mismatch"):
        research_load(args["output"] / "manifest.json", r["manifest_sha256"])


def test_token_measurement_rejects_batchencoding_and_nonprefix(tmp_path: Path):
    args = bundle(tmp_path)
    d = candidate_load(args["candidate"], args["candidate_sha256"])

    class Encoding:
        def apply_chat_template(self, *a, **kw):
            return {"input_ids": [1, 2]}

    with pytest.raises(ValueError, match="tokenization"):
        token_rows(d, Encoding())

    class NonPrefix:
        def apply_chat_template(self, *a, **kw):
            return [1] if kw["add_generation_prompt"] else [2, 3]

    with pytest.raises(ValueError, match="tokenization"):
        token_rows(d, NonPrefix())


def test_token_measurement_file_no_overwrite_and_budget_check(tmp_path: Path):
    args = bundle(tmp_path)
    d = candidate_load(args["candidate"], args["candidate_sha256"])
    with pytest.raises(ValueError, match="must not exist"):
        write_token_inventory(d, FakeTokenizer(), args["token_inventory"])
    enforce_runtime_budget(d, FakeTokenizer(), 1024)
    with pytest.raises(ValueError, match="silent truncation forbidden"):
        enforce_runtime_budget(d, FakeTokenizer(), 64)


def test_direct_research_reader_cannot_implicitly_authorize_operator(tmp_path: Path):
    from awf.training.research_data import load_research_dataset

    args = bundle(tmp_path)
    result = prepare_research(**args)
    with pytest.raises(ValueError, match="operator authorization"):
        load_research_dataset(args["output"] / "manifest.json", result["manifest_sha256"])
