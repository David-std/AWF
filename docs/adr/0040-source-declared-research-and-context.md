# ADR-0040 — Source-declared research use and explicit context limits

Date: 2026-12-09. Status: experimental implementation stacked on draft PR #48.

## Context

The candidate role in ADR-0039 deliberately cannot train. The next increment needs a concrete source-use decision and actual prompt/completion limits, without calling all external data owner-authored or treating an English detector observation as a Spanish result. The user authorized changes to AWF toward the reconstruction objective; this does not supply independent legal or semantic certification.

Published dataset cards declare Apache 2.0 (CoEdIT/IteraTeR), CC BY-NC 4.0 (mEdIT) and field/model-dependent terms (Beemo). Of Beemo's ten generating models, this policy admits only the three whose publisher cards were checked for MIT/Apache declarations: Zephyr-7B-beta, Mistral-7B-Instruct-v0.1 and Mixtral-8x7B-Instruct-v0.1. Other model families are deferred for separate terms review, not described as universally prohibited.

## Decision

Add a source policy bound to actual dataset/model card bytes and immutable repository revisions. The explicit use scope is `NONCOMMERCIAL_LOCAL_RESEARCH`, based on `SOURCE_PUBLISHED_LICENSE_DECLARATIONS`. Commercial use, redistribution and independent chain-of-title verification are not authorized or claimed. This is a bounded operational research decision using published declarations, not an opinion that every underlying asset has independently verified rights. The production source-rights/adjudication machinery for historical rules is unchanged.

Beemo admission refers to the original `model_output` → expert `human_edits` mapping preserved by curation, not `human_output` or arbitrary LLM-edited fields. The generator identity remains a dataset assertion, not independently attested model execution. The declared license must match the pinned publisher-card header, with no ambiguous duplicate/multiple license declarations. Generator cards/revisions are retained and hashed too.

Create schema 2.1 / role `EXTERNAL_RESEARCH`, separate from `EXTERNAL_CANDIDATE`, with two explicit loader flags: research opt-in and operator authorization. The candidate role stays non-executable. Research data can enter a deliberate local research SFT path without claiming to be scholarly gold, owner-authored content, or independently cleared for public/commercial release.

Before selection, calculate exact per-record token lengths using the runner's own message formatter and the pinned Qwen tokenizer, no truncation, no weights and no reserve reads. Select only pairs fully fitting 1,024 tokens. Preserve excluded originals and per-ID reasons; do not silently shorten or split evidence. Recompute current template/tokenizer lengths before loading model weights for a real research execution. A mismatched profile context or overflow fails before gradient updates.

## Consequences and alternatives

- The real source/length filter leaves 8,219 train and 712 development pairs. Only 229 training pairs are direct AI-to-expert reconstructions; general editing support is not relabeled as reconstruction.
- Initial profile: 1,024 context, 128 optimizer steps, LoRA rank 8, accumulation 4. This is a bounded infrastructure/research pilot, not a complete pass over the corpus or proven GPU fit.
- The prior 450-example group reserve stays at its original private location, untouched and unopened; schema descriptors retain its actual prior hash. It is previously curated material, not new independent academic gold. A later evaluator must verify its source/physical bytes/use scope before reading it.
- Automatic translation, blanket acceptance of all model-output terms, silent truncation and automatic publication of datasets/adapters were rejected. More context is not assumed to fit the reported 6-GB GPU until measured.
- Synthetic tests prove mechanics. Source declarations can be mistaken/incomplete, group/author metadata remains incomplete, and neither token fit nor experimental reuse proves semantic or detector improvement.
