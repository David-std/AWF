# AWF — external-corpus continuation, 2026-12-09

Branch: `feat/s3-external-corpus-preparation`, directly based on draft PR #47 at `1ab55548e3b0024df42865b57155642b51789783`. Preserve the parent draft stack and parallel #44. This continuation changes neither main/develop nor any old model artifact.

## Implemented and exercised

- A private external-corpus importer with source/provenance hash validation, strict JSON and path bounds, source allowlists, known-group separation and deterministic quota-based selection.
- A schema-2 `EXTERNAL_CANDIDATE` reader enabled only by `--allow-external-candidates`. Real runner preflight consumes 8,800 train + 750 development records with zero gradient updates. `--execute` rejects candidate data before any ML import.
- The 450 reserved records are actual text bytes but have already been examined during curation. They are marked `PREVIOUSLY_CURATED_GROUP_RESERVE_NOT_INDEPENDENT_GOLD`. Development provenance does not contain them; training loading opens neither their text file nor their separate provenance.
- Configured objectives: 6,000 EN support + 2,000 ES support + 800 EN AI-to-expert candidate train rows. No automatic translation or English-to-Spanish performance assumption.
- All corpora/weights remain outside Git; no detector/API/GPU call occurred.

## Actual private artifacts on this Cloud computer

These paths belong to the current Cloud workspace, not the user's historical ASUS training machine:

- Raw downloaded snapshots: `/workspace/work/awf-data-research/`.
- Curator, unit tests and verified full candidate bundle: `/workspace/work/awf-curation-v1/`; bundle `final/` has 145,836 unique candidates, decision audit, source cards, hashes and 80-row review sample.
- New pilot: `/workspace/work/AWF/.awf/external-pilot-v1/`.
- Pilot build receipt: `/workspace/work/AWF/.awf/external-pilot-v1-build.json`.

Do not delete or reconstruct these as if they were the original run. Raw data was not uploaded to GitHub. The standard chat-output path `/codex/.../output` is unavailable on this selected Cloud machine (no write permission; `sudo` absent), so no downloadable attachment is claimed.

Pilot manifest SHA: `9a2ec55aee7e99216fbcca1ee7daf8f4216c3f9ff95c73fc870c60fe56c9076a`.
See the [external-corpus guide](../EXTERNAL_CORPUS_S3.md) for train/development/reserve hashes and exact counts. Preparation and preflight were run against the actual private candidate bundle, not test fixtures.

## Verification on Linux / Python 3.12

- Full suite: **599 passed** (573 inherited + 26 external-pilot cases, including parametrized negatives).
- Ruff 0.14.0 lint and formatting: passed.
- Pyright 1.1.406: zero errors/warnings.
- `uv lock --check`: passed, lock unchanged.
- `uv build`: wheel and sdist built successfully.
- Live private preparation returned exact configured quotas; runner returned `PREFLIGHT_ONLY`, no reserve opening and zero updates.

The published commit's separate Ubuntu/Windows × Python 3.12/3.13 CI is visible on its draft PR; local results do not substitute for that matrix. No new ASUS/GPU/Colab test is claimed.

## Decisions and what remains

Read ADR-0039, `EXTERNAL_CORPUS_S3.md`, `config/training/external_candidate_mix_v1.json`, `training/external_corpus.py` and the tests. Third-party data must not be reclassified as owner-authored or synthetic merely to pass the old reader.

The user confirmed Phrasly Ultra as the vendor inspiration. Its published 59/60 zero-Pangram-AI cases are vendor evidence, not an AWF result or a source of training outputs. General editing support is not interchangeable with AI-to-expert reconstruction. Translation creates a derivative; retain ancestry and group the original and translated versions together if a later experiment uses it.

Next: decide source-use eligibility and pilot quality using the stratified review sample, measure prompt+completion token lengths against the real tokenizer, and add a separately documented execution-approved external-data path. Then a deliberate bounded SFT run can be considered. Candidate preflight itself grants neither rights nor semantic/gold approval. No independent academic holdout was created in this task.

## Later tokenizer measurement (same candidate snapshot)

The CPU-only profiler succeeded with Qwen's exact pinned tokenizer, Transformers 5.0.0, tokenizers 0.22.2 and Jinja2 3.1.6. It used the runner's actual message formatting, explicit token IDs (`return_dict=False`), no truncation, no weights, no GPU, no reserve reads. Private profiler: `/workspace/work/awf-tokenization/profile_budget.py`; private metadata: `.awf/external-pilot-v1/token_budget.json`. Public metadata-only copy: `provenance/external-pilot-token-budget-2026-12-09.json`.

At 256 tokens, 7,967/8,800 training conversations fit, but only 202/800 AI→expert pairs fit and 394 of those prompts already reach the limit. At 1,024 tokens, 8,720/8,800 fit, including 730/800 reconstruction pairs. Maximum is 2,129 tokens. Do not reuse the 256-token smoke profile for this corpus without an explicit overflow policy. GPU fit is unmeasured. No training was performed.

Initial code commit `05b74e7525c26aea0722a5a700bce15be5b3c1a2` is on [draft PR #48](https://github.com/David-std/AWF/pull/48). Its initial Linux CI jobs passed; Windows and the later documentation commit each require their own final status check. This addendum changes metadata/docs only, not executable training code.
