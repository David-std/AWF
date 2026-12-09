# External corpus: private bilingual candidate pilot

The preparation command imports the private `awf-curation-0.1.0` bundle and selects a bounded pilot. Its source inventory has 245,497 examined records, 97,175 quarantined rows, 2,486 exact duplicates consolidated, and 145,836 candidates. These are curation counts, not measured detector or academic performance.

## Initial mix

| Track | Candidate train | Development | Reserved | Source/terms |
|---|---:|---:|---:|---|
| General editing EN | 6,000 | 500 | 300 | CoEdIT/IteraTeR, source-declared Apache |
| General editing ES | 2,000 | 200 | 100 | mEdIT, noncommercial review |
| AI → expert revision EN | 800 | 50 | 50 | Beemo, field/model terms review |
| Total | 8,800 | 750 | 450 | 10,000 distinct examples |

No English examples are automatically translated. The Spanish share uses existing Spanish examples. General editing pairs do not become AI-reconstruction pairs just because they are in one pilot; source and objective tracks remain explicit in `preparation.json` and private provenance.

## Prepare and inspect

```sh
uv run python -m awf.training.external_corpus \
  --curation /private/curation/manifest.json \
  --curation-sha256 ACTUAL_SHA256_OF_CURATION_MANIFEST \
  --plan config/training/external_candidate_mix_v1.json \
  --output .awf/external-pilot-v1

uv run python -m awf.training.runner \
  --manifest .awf/external-pilot-v1/manifest.json \
  --manifest-sha256 ACTUAL_SHA256_RETURNED_BY_PREPARATION \
  --profile config/training/local_lora_0_5b.json \
  --allow-external-candidates
```

Without `--execute`, the second command performs CPU preflight and imports no torch/TRL. The candidate role also rejects `--execute` before importing an ML library. `--owner-authorized` does not turn this role into an execution-approved dataset.

Preparation writes new files only, never replacing the input or an existing pilot. Keep all data under `.awf/` or equivalent private storage. Git contains only code, configuration, synthetic tests and metadata documentation.

## Reserve and evidence boundaries

`evaluation-only/holdout.jsonl` is a group-reserved partition of previously curated text, not an independent academic benchmark. Its real byte hash and group IDs are included in the manifest, using the existing `SEALED_NOT_READ` descriptor at training load. The evaluator must later check the actual reserved-file hash before reading it. `evaluation-only/provenance.jsonl` contains its separate lineage. Neither file is opened by the training loader. The main `provenance.jsonl` contains train/development rows only.

The preparation reads all selected texts while constructing partitions. Group metadata is known only to the extent supplied by the corpus. It cannot prove author separation where identities are absent, or discover all semantic duplicates. Candidate status does not establish source truth, copyright clearance, scholarly gold, cross-language transfer, or Pangram/Turnitin success.

The published vendor Phrasly benchmark is context for the project objective; no Phrasly outputs or detector scores are training targets here. An English result is not a Spanish result, and no evidence establishes that English detectors are universally stricter.

## Measured local execution, 2026-12-09

The command ran against the private prepared corpus and returned exact plan quotas. Pilot manifest SHA-256:

`9a2ec55aee7e99216fbcca1ee7daf8f4216c3f9ff95c73fc870c60fe56c9076a`

- Train file: `00ef6f39770418ff699bd8c06800137860054283c42c8b16e1c818231d48cfb9`.
- Development file: `4fd6728a9f901209809ed9788ab9eca96bdc94325a3b0b5a65fbcce49ee0b9fb`.
- Reserved examples: `887e71596d34957ef47b3faa9f89cb9ce772f52fdda405248f7dd86628060ab4`.

The local training runner returned `PREFLIGHT_ONLY`, 8,800 train and 750 development rows, zero gradient updates, and no reserve opening. At that preparation stage, GPU memory, validation loss and model quality were not measured; the later CPU-only tokenizer measurement is below.

## Measured tokenizer budget, same private pilot

CPU-only Transformers 5.0.0, tokenizers 0.22.2 and Jinja2 3.1.6 loaded only the pinned Qwen tokenizer, with no model weights or torch. Tokenization used the actual runner `_dataset_view` system/user/assistant messages and `apply_chat_template(tokenize=True, return_dict=False, add_generation_prompt=False)` on prompt + completion, without truncation. The reserved partition and its provenance were not opened.

| Training subset | Records | Fits 256 | Fits 512 | Fits 1,024 | Fits 2,048 |
|---|---:|---:|---:|---:|---:|
| All | 8,800 | 7,967 | 8,396 | 8,720 | 8,799 |
| EN support | 6,000 | 5,850 | 5,991 | 5,997 | 6,000 |
| ES support | 2,000 | 1,915 | 1,919 | 1,993 | 2,000 |
| AI→expert EN | 800 | 202 | 486 | 730 | 799 |

The inherited 256-token smoke profile would truncate 598/800 reconstruction pairs; 394 reconstruction prompts already reach that limit before completion. At 1,024, 80/8,800 complete training conversations still exceed the budget (70 are reconstruction pairs). The longest conversation has 2,129 tokens. Keep these cases intact in the source snapshot; do not silently truncate, relabel or discard them. A future execution policy must choose a measured memory-safe context limit and explicitly report any overflow exclusions or separately validated segmentation.

[Full metadata-only token report](../provenance/external-pilot-token-budget-2026-12-09.json) includes per-language/track train and development percentiles. It is a length measurement, not GPU fit or model accuracy. Failed profiler setup attempts (missing Jinja2, then the Transformers 5 BatchEncoding return default) were corrected before this successful measurement; no failure was recorded as a valid token count.

## Next execution increment

Review source-specific conditions and the 80-row stratified curation sample, decide which source/operation subset is eligible for research training, and use the measured prompt+completion token lengths to choose a bounded context policy. Introduce a separately documented execution-approved role/policy when those decisions are concrete. Preserve this candidate snapshot rather than mutating its rights flags. Keep English and Spanish quality and detector experiments separate, and record translation ancestry if a later experiment uses translated material.
