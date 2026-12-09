# External research subset: source declarations and lossless context policy

This continuation turns the private external candidate pilot into a bounded noncommercial research subset. It records the evidence used and the restrictions adopted; it does not certify legal title or academic gold.

## Selection observed on the actual private pilot

| Objective | Train | Development |
|---|---:|---:|
| General editing EN | 5,997 | 500 |
| General editing ES | 1,993 | 199 |
| AI → expert revision EN | 229 | 13 |
| Total | 8,219 | 712 |

All selected full conversations fit 1,024 tokens with the exact pinned Qwen tokenizer and the actual runner system/user/assistant formatter. The original 8,800/750 candidate partitions remain immutable. Across them, 583 examples were excluded first for generator terms outside this policy and another 36 for context overflow. A record with both conditions is counted under the first exclusion reason. Original text is not truncated or destructively deleted.

The old 450-row reserved partition is not copied or opened by this process; its descriptor still points to the prior content digest. The canonical reserve remains under the candidate snapshot's `evaluation-only/` directory. It is not an independent unseen gold set.

## Source policy

`config/training/external_research_sources_v1.json` binds five dataset cards and three generator cards to SHA-256 bytes and immutable revisions. The actual snapshots remain in private storage and can be reacquired at the recorded pinned URLs. License headers are checked against the explicit declaration. Source allowlisting is a local noncommercial research decision based on those published declarations, with independent-rights verification explicitly false.

- CoEdIT / IteraTeR: source-declared Apache 2.0, with underlying-source uncertainty retained.
- mEdIT: source-declared CC BY-NC 4.0; this protocol has no commercial/public-weight authorization.
- Beemo: only the original model-output → expert-edit fields, restricted to Zephyr-7B-beta (MIT), Mistral-7B-Instruct-v0.1 and Mixtral-8x7B-Instruct-v0.1 (Apache). Other generators are excluded pending separate review. The general Beemo MIT tag alone is insufficient because its card distinguishes prompts, human-written answers, model outputs and expert edits.

The generator-card snapshots describe published terms, not proof of which precise weights produced an old output. This policy does not change formal source-rights verdicts for AWS, authorize redistribution, or grant manuscript acceptance.

## Measure, prepare, preflight

Tokenization is optional and isolated from the ordinary runtime. The measured environment used Transformers 5.0.0, tokenizers 0.22.2 and Jinja2 3.1.6, without torch or model weights.

```sh
uv run python -m awf.training.token_budget \
  --manifest .awf/external-pilot-v1/manifest.json \
  --manifest-sha256 CANDIDATE_SHA256 \
  --output .awf/external-pilot-v1/token-inventory-v1.json

uv run python -m awf.training.research_data \
  --candidate .awf/external-pilot-v1/manifest.json \
  --candidate-sha256 CANDIDATE_SHA256 \
  --tokens .awf/external-pilot-v1/token-inventory-v1.json \
  --tokens-sha256 TOKEN_INVENTORY_SHA256 \
  --policy config/training/external_research_sources_v1.json \
  --policy-sha256 SOURCE_POLICY_SHA256 \
  --evidence /private/pinned-publisher-cards \
  --max-length 1024 --output .awf/external-research-v1

uv run python -m awf.training.runner \
  --manifest .awf/external-research-v1/manifest.json \
  --manifest-sha256 RESEARCH_MANIFEST_SHA256 \
  --profile config/training/external_research_lora_0_5b.json \
  --allow-external-research --owner-authorized
```

The last command is CPU preflight only. It produced `PREFLIGHT_ONLY`, 8,219 train / 712 development records and zero gradient updates on the real subset. Deliberate execution still requires `--execute` and a verified CUDA setup. The runtime rechecks the current tokenizer/message lengths before model weights are loaded. It rejects a smaller or otherwise mismatched context policy rather than silently clipping examples.

The research role is not an independent legal attestation: `--owner-authorized` records explicit operator authorization for this bounded experiment. It cannot claim commercial use or independent source verification through a metadata toggle. The older owner/synthetic contracts and the candidate execution rejection remain supported.

## Private artifacts and hashes

- Candidate manifest: `9a2ec55aee7e99216fbcca1ee7daf8f4216c3f9ff95c73fc870c60fe56c9076a`.
- Per-record token inventory: `692bdf5f30aac3ae45246b6846a0ce8b35314c2a847b3a5da66b6c5bac6f8566`.
- Published-declaration source policy: `678eaa7835ef133109513a3fc7d785ebfaca066782876b9bfb746e293de36d96`.
- Research manifest: `1dbc9669b9a94337544c423f588f5406debcc9f1e47d7aedb15f6775f97a87bc`.
- Train bytes: `a4bf3c3ba490c1a3033fbd327fb125cd158dd623541bb7669ad12ab86ccd4b0b`.
- Development bytes: `3fbbbcbf0fb0c7fb0ee14c15784d2d5fd083cea72dd655a61864694b41cd48e4`.

Private output contains train/development rows, development-only provenance, the pinned source policy, evidence snapshots, the token inventory and a per-ID exclusion audit. These files, publisher-card bodies and trained weights are not in Git. Metadata-only results are in the readiness report under `provenance/`.

## Next actual experiment

Validate GPU memory and throughput using the bounded 128-step profile before claiming it fits an RTX 4050 or a notebook quota. The direct reconstruction set is small, and most examples support editing rather than detector-specific reconstruction. Preserve separate ES/EN validation and obtain more directly aligned data rather than treating translation or a third-party score as proof of transfer. No Pangram/Turnitin observation or model-quality gain was measured here.
