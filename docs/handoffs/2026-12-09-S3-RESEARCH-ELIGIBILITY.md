# AWF — source-declared research/context continuation, 2026-12-09

Branch `feat/s3-external-research-eligibility` starts directly at PR #48 final commit `091c31332b27343a365595506678ba5592962f9f`. Keep the draft stack intact; do not merge/retarget older PRs or the parallel #44. No historical ASUS run or main/develop branch was changed.

## Completed on actual private data

- Source declaration policy for five datasets, with pinned publisher-card bytes/revisions/URLs. Beemo is restricted to expert edits of three source-declared MIT/Apache generator families; other generator conditions are deferred. The use scope is local noncommercial research, not independently verified title or redistribution clearance.
- Exact per-record token inventory on all 8,800 candidate train + 750 development conversations, using the runner's actual messages and exact Qwen tokenizer revision. No weights, gradients, reserve or external manuscript submission.
- Deterministic source/length filter leaves 8,219 train + 712 development pairs. Training objectives: 5,997 EN support, 1,993 ES support, 229 direct AI→expert pairs. First-reason audit excludes 583 records on generator-policy grounds and another 36 on context. No text is truncated; original candidate/source files remain intact.
- Every selected conversation was re-tokenized and fits 1,024 tokens. The subset was reproduced with the same manifest SHA.
- Added an explicitly opted-in and operator-authorized `EXTERNAL_RESEARCH` reader/runner path. The unreviewed candidate role remains non-executable. A real execution would recheck current template/tokenizer lengths before model weights; no execution occurred in this task.
- The 450-row prior reserve remains untouched in the original candidate folder. Only its original digest/groups are carried forward; it is still previously curated material, not independent gold.

## Private paths on this Cloud computer

- Repository: `/workspace/work/AWF`.
- Raw data and complete curation: paths documented in prior handoff `2026-12-09-S3-EXTERNAL-CORPUS.md`.
- Publisher evidence cards: `/workspace/work/awf-source-review/` (five dataset cards + three generator cards, pinned by policy).
- Original candidate snapshot: `.awf/external-pilot-v1/`.
- Per-record token inventory: `.awf/external-pilot-v1/token-inventory-v1.json`.
- Research subset: `.awf/external-research-v1/`; reproduced copy `.awf/external-research-v1-reproduced/`.
- Isolated CPU tokenizer environment: `/workspace/work/awf-tokenization/.venv/`, Transformers 5.0.0, tokenizers 0.22.2, Jinja2 3.1.6. Core runtime does not depend on them.

Research manifest SHA `1dbc9669b9a94337544c423f588f5406debcc9f1e47d7aedb15f6775f97a87bc`. Token inventory SHA `692bdf5f30aac3ae45246b6846a0ce8b35314c2a847b3a5da66b6c5bac6f8566`. Source policy SHA `678eaa7835ef133109513a3fc7d785ebfaca066782876b9bfb746e293de36d96`. Train/development hashes and source URLs are in the guide/config. No corpus text, publisher-card bodies, adapter weights or credentials were pushed to GitHub.

## Local checks

Linux / Python 3.12: 624 pytest PASS (599 inherited + 25 source/context cases), Ruff 0.14 lint/format PASS, Pyright 1.1.406 zero errors/warnings, `uv lock --check` PASS, wheel/sdist build PASS. The real subset loaded through runner preflight with the new flags and profile, returning zero gradient updates and no reserve reads. Runtime-budget check was exercised with the actual pinned tokenizer on every selected train/development pair, no weights or GPU. Synthetic tests cover bad licensing evidence/scope, unknown generators, context loss, token metadata binding, operator opt-ins, direct-reader authorization, no overwrite and pre-weight-load runtime drift rejection.

Check the exact published commit's own Ubuntu/Windows × Python 3.12/3.13 CI rather than inheriting PR #48 results. No GPU/ASUS/Colab fit or new trained adapter is claimed.

## Next smallest actual experiment

Read ADR-0040, `EXTERNAL_RESEARCH_S3.md`, the public source policy, `token_budget.py`, `research_data.py` and runner changes. The new 1,024-token / 128-step / accumulation-4 profile is a bounded pilot, not full-corpus training or proven 6-GB GPU fit. Verify a real authorized CUDA device and environment, then run the deliberate small experiment and record actual peak memory, updates, loss and adapter hashes. Source-based eligibility is not independent semantic/gold validation. The 229 directly aligned training pairs are a limitation for the VNText objective; obtain more targeted data and preserve ES/EN evaluation separation. No detector observation was made here.
