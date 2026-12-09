# ADR-0039 — External-corpus candidate import and bilingual pilot

Date: 2026-12-09. Status: implemented engineering candidate on a draft stacked on PR #47; no new gradient run or independent gold.

## Problem

The private curation run produced 145,836 mechanically filtered candidates. The existing training reader accepts only `SYNTHETIC_SMOKE` and `OWNER_AUTHORED`; relabeling third-party corpora as either would be false. Loading every row also hides the difference between general editing support and AI-to-expert reconstruction, and the English/Spanish imbalance.

## Decision

Add a stdlib preparation adapter in `awf.training.external_corpus`, adjacent to the existing offline training code. Read a caller-SHA-pinned curation inventory, verify every candidate/provenance shard, bind original/prompt/output hashes, preserve known group and normalized-text partitions, and select a deterministic bounded pilot from source allowlists and explicit objective/language/terms tracks. Refuse overwrite, traversal, symlink paths, malformed inventories, duplicate IDs/keys, unknown roles and insufficient quotas.

The initial plan selects 6,000 English editing-support + 2,000 Spanish editing-support + 800 English expert-edited-AI records for candidate training; 750 development and 450 reserved records remain separate. Reserve complete known groups before selecting training rows; no oversampling or automatic translation. The current configuration records noncommercial and mixed-source terms without merging or certifying their legal status.

Introduce schema `2.0.0` / role `EXTERNAL_CANDIDATE` for opt-in preparation/preflight only. This role cannot execute gradients, even with the existing owner flag. Legacy schema 1.0 behavior remains supported with its existing manifest bounds. The larger v2 metadata bound accommodates actual group lists without weakening row/file limits. Receipt/provenance hashes are bound to the external manifest. No new signature/governance framework is introduced.

The reserve contains actual derived bytes, but comes from material already examined during curation. Label it `PREVIOUSLY_CURATED_GROUP_RESERVE_NOT_INDEPENDENT_GOLD`; never claim it was independently unseen. Development provenance excludes reserved text. Training loading reads neither reserved examples nor reserved provenance, and does not certify the unopened reserve file's physical integrity; a later evaluator must verify that file against the descriptor before use.

## Alternatives and limits

- Training on all 145,836 rows immediately: obscures weak labels, source terms, imbalance and objective mismatch.
- Calling external data owner-authored, silently granting rights, or generating fictional holdout hashes: rejected.
- Treating an English detector result as a Spanish result: rejected. Translation may be studied later with original/translation grouped together and translator provenance recorded.
- Treating curated heuristics as proof of semantics: rejected. They produce candidates, not source-grounded academic gold.
- This importer does not redo exhaustive semantic/near-duplicate search; it checks the pinned curation result. Unknown author identities and unknown upstream document identities remain limitations.

## Consequences

The first practical deliverable is a usable private pilot and tested preflight, not a claim of training eligibility. Actual external-corpus SFT still requires a separately reviewed execution policy/source-use decision, a token-budget check against the chosen tokenizer/profile and a deliberate execution command. This change does not silently promote public dataset cards to legal authority or candidacy to scientific acceptance.
