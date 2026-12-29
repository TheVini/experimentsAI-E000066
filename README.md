# E000066 — Projecting fields of JSON tool outputs: tokens saved and answer accuracy of a local 7B model

<!-- BEGIN:index-row (copied from the index of the experimentsAI project) -->
This repository is one experiment of the [experimentsAI](https://github.com/TheVini/experimentsAI-core-public) project; its entry in the project index:

| Field | Value |
|---|---|
| Experiment | E000066 |
| Techniques | synthetic JSON tool outputs (15 records, 13 fields), static schema projection to six fields, arms: indented JSON, minified JSON, projected minified JSON, seven question types (five in schema, two off schema), string-checkable answers, local LLM inference (vLLM, greedy), cluster bootstrap over question types |
| References | [1], [2], [3], [4] |
| Pros / cons | + Pre-registered; the validity gate passed (full arm 50.8%) so accuracy could move in both directions; the compact arm separates whitespace from field removal; Large and certain token saving: 74.2% of the tool output (2975 to 769 tokens) with accuracy indistinguishable from the full output (+0.8 pp); Shows the cost of a wrong projection: 100% to 0% on questions needing a dropped field / − Non-inferiority at 2 pp is not confirmed: five clusters give an interval of -8.3 to +11.7 pp, so no-loss cannot be claimed; The projection was chosen knowing the questions, so the in-schema comparison is optimistic; an agent must guess the fields; Synthetic 15-record outputs, string checkers, one 4-bit 7B model; accuracy on the whole-list questions was near the floor for all arms (12% to 33%) |
| Potential benefits | Practical: for small local models, dropping unused fields from a JSON tool output saved about three quarters of the tokens without a measurable accuracy change when the kept fields are right; a projection that misses a needed field makes the question unanswerable, so it should be paired with a way to ask for more fields |
| Processing time | 00:31:55 |
| Conclusion | H1 is not supported: the token saving is confirmed but the no-loss claim is not. Projecting 15 JSON records of 13 fields to the 6 fields that the questions need cut the mean tool-output tokens from 2975 to 769 (74.2%, 95% interval [74.1, 74.2], C1 confirmed), and on the 120 in-schema questions Qwen2.5-7B-Instruct-AWQ answered 51.7% correctly with the projected output against 50.8% with the full output (+0.8 pp, interval [-8.3, +11.7], Holm p 0.31; C2, non-inferiority within 2 pp, not confirmed because the interval over five question types is wide). Minifying the JSON alone (2285 tokens) changed nothing (50.0%, -0.8 pp [-2.5, 0.0]). Accuracy was low for the whole-list questions (latest update 12% full, 33% projected; ids tagged urgent 21%, 25%) and 100% for owner lookups; no type changed by a clear amount. When the question needed a dropped field (url, region) the projected arm answered 0% against 100% for the full arm, the cost of projecting the wrong fields. Limits: synthetic records, five in-schema types, one 4-bit 7B model, a static projection chosen with knowledge of the questions, and a 2 pp margin that five clusters cannot confirm. |
| Concluded on | 2026-12-28 |
| Fields that may benefit | agent tool use, context engineering, LLM evaluation |
| Relevance at conclusion | 2.00N 1.5 · E 1.5 · R 3 · T 1.25 · A 2.5 · C 3 |
| Relevance at last commit | 2.00N 1.5 · E 1.5 · R 3 · T 1.25 · A 2.5 · C 3 |
| DOI (Zenodo) | [10.5281/zenodo.25754066](https://doi.org/10.5281/zenodo.25754066) (all versions); v1.0.0: [10.5281/zenodo.25754067](https://doi.org/10.5281/zenodo.25754067) |
| Hugging Face dataset | [Vigomba/experimentsAI-E000066](https://huggingface.co/datasets/Vigomba/experimentsAI-E000066) |
<!-- END:index-row -->

Author: Vinicius Gomes de Barros ([ORCID 0009-0008-5124-9603](https://orcid.org/0009-0008-5124-9603), [LinkedIn](https://www.linkedin.com/in/vinicius-g-9364885a/)).

Browse all published experiments on the Hugging Face Space: [Vigomba/experimentsAI](https://huggingface.co/spaces/Vigomba/experimentsAI).

Status: **concluded** · Concluded on: 2026-12-28 · ERS at conclusion: 2.00 · ERS at last commit: 2.00 · Total processing time: 00:31:55 (sum of all run durations in `logs/runs.jsonl`, smoke test included) · Queue of 2026-12-24 · Plan pre-registered by the commit named in `experiment.yaml` (`hypothesis.preregistered_commit`), pushed to `origin/exp/E000066` before the first final model run. `derived_from`: E000022 (truncation of long tool outputs, same local setup).

## 1. Intention and hypothesis

Tool calls often return many fields that the task never uses. Removing them before the model reads the output (projection) saves tokens; the claim of the queue is that it cuts 40% or more of the tokens without losing more than 2 pp of accuracy. This tests it on a local 7B model with synthetic JSON outputs whose answers are checkable by string.

- **Tool output (`src/rules.py`):** 15 records with 13 fields each (id, name, owner, status, size, created, updated, url, tags, checksum, notes, priority, region), generated from a seed; values are random and unrelated to any real data.
- **Questions (seven types, one question per probe):** in schema (answerable from the six kept fields id, owner, status, size, updated, tags): largest size (id), count of items with status "failed", owner of an item, most recently updated item (id), ids of items tagged "urgent"; off schema (need a dropped field): url of an item, region of an item. Answers are checked by string (ids and numbers by set or first number, owner and region by containment, url by containment).
- **Probes:** 24 per in-schema type (120) and 12 per off-schema type (24); each probe has its own random records, so no draws are repeated. 144 probes x 3 arms = 432 answers.
- **Arms:** `full` (indented JSON), `compact` (the same fields, minified JSON), `projected` (the six kept fields, minified). The compact arm separates the saving from whitespace from the saving from field removal.
- **Model:** Qwen2.5-7B-Instruct-AWQ in vLLM, greedy, at most 60 new tokens; system message "You answer questions about the output of a tool. Use only the tool output."; the tool output and the question are in the user message.
- **Validity gate:** the `full` arm answers 20% to 95% of the in-schema probes.
- **Confirmatory (family of 2, Holm):** C1 mean token reduction of the tool output, `projected` against `full`, at least 40% (lower end of the 95% bootstrap interval over the 120 in-schema probes); C2 accuracy `projected` - `full` > -2.0 pp on the in-schema probes (non-inferiority; one-sided cluster bootstrap over the five types, 10 000 resamples). **H1** = gate passed, C1 and C2 confirmed at Holm p < 0.05.
- **Exploratory (uncorrected):** `compact` against `full`; `projected` against `compact`; accuracy on off-schema probes by arm (the cost of projecting the wrong fields); per-type table; tokens.
- **Adaptation of the queue entry:** the queue entry asks for total tokens across a whole loop; this is a single call, so the total is the prompt (system and user message) and the tool output is reported separately; the 40% target is for the tool output only; the projection is static and decided by the question family, not learned.
- **Expectation written before the run:** the token reduction is large by construction (six of 13 fields, minified) so C1 is nearly certain; the question is accuracy, and I expect the 7B model to do better, or not worse, with the shorter output; I put H1 at about 60%, with C2 the uncertain part given only five clusters.
- **Disclosure:** the analysis was tested on synthetic answers; a real smoke test (24 probes) ran before the pre-registration and is not used for any decision (smoke, 24 probes of both kinds: accuracy full 54%, compact 54%, projected 33% with off-schema probes included; mean tool-output tokens 2975, 2286 and 769; the plan was not changed); `HF_HUB_OFFLINE=1` is set in the run scripts.
- **Literature (two real searches, 2026-12-28):** [1], [2], [3]; no controlled study of the accuracy effect of field projection was found; the closest numbers concern format changes (TOON, TRON), not field removal.

## 2. Methodology

### 2.1 Data
No external data; the tool outputs and questions are generated by `src/rules.py` (fixed seed in `configs/protocol.yaml`).

### 2.2 Model
Qwen/Qwen2.5-7B-Instruct-AWQ (about 5.5 GB, Hugging Face, local `.models` cache), vLLM, greedy.

### 2.3 Reproduce
```bash
cd experiments/E000066-json-field-projection
uv sync --frozen && bash scripts/reproduce.sh      # needs the model in ../../.models (see E000022) and a C compiler for Triton, or tools/zigcc
```

### 2.4 Environment
Windows 11 26H2 (build 26300.10253); WSL2 2.4.11.0, kernel 5.15.167.4-microsoft-standard-WSL2; Ubuntu 24.04.1 LTS; NVIDIA driver 621.01; RTX 3060 12 GB; uv 0.14.0; Python 3.12 (managed); vLLM as in `uv.lock`. Greedy decoding, not bit-deterministic across batches.

## 3. Results

Numbers from `scripts/analyze.py` (`results/summary.md`). 432 model answers (144 probes x 3 arms); the final run took 18 min including loading the model.

### 3.1 Accuracy and tokens by arm, and the confirmatory contrasts

| Arm | Accuracy in-schema (%) | Accuracy off-schema (%) | Tool-output tokens (mean) |
|---|---|---|---|
| full | 50.8 | 100.0 | 2975 |
| compact | 50.0 | 100.0 | 2285 |
| projected | 51.7 | 0.0 | 769 |

Validity gate: the full arm answers 50.8% of in-schema probes (required 20% to 95%): **passed**

Confirmatory (in-schema probes; Holm over 2)

| Contrast | Estimate | 95% CI | p | p (Holm) | Confirmed? |
|---|---|---|---|---|---|
| C1 token reduction projected vs full (>= 40%) | 74.2 pp | [74.1, 74.2] | 0 | 0 | yes |
| C2 accuracy projected - full (> -2.0 pp) | 0.8 pp | [-8.3, 11.7] | 0.3061 | 0.3061 | no |

H1 (gate, C1 and C2): **not supported**

Exploratory (uncorrected)

| Contrast | Difference (pp) | 95% CI (pp) |
|---|---|---|
| in-schema compact - full | -0.8 | [-2.5, +0.0] |
| in-schema projected - compact | +1.7 | [-8.3, +12.5] |
| off-schema projected - full (probe level) | -100.0 | n/a |
| off-schema compact - full (probe level) | +0.0 | n/a |

By question type, accuracy (%)

| Type | full | compact | projected |
|---|---|---|---|
| max_size | 54 | 54 | 42 |
| count_failed | 67 | 67 | 58 |
| owner_of | 100 | 100 | 100 |
| latest_updated | 12 | 12 | 33 |
| tag_urgent | 21 | 17 | 25 |
| url_of | 100 | 100 | 0 |
| region_of | 100 | 100 | 0 |


**Reading by the pre-registered analysis:** the gate passed (full arm 50.8%), C1 is confirmed (74.2% fewer tool-output tokens) and C2 is not (+0.8 pp, interval [-8.3, +11.7]; the 2 pp margin cannot be confirmed with five clusters). **H1 is not supported**, because it needs both claims.

### 3.2 Exploratory comparisons (uncorrected)
- **Whitespace alone does not matter.** Minified against indented JSON: 23% fewer tokens, -0.8 pp [-2.5, 0.0].
- **Projection against minified JSON:** +1.7 pp [-8.3, +12.5]; no clear effect.
- **Where accuracy was low:** latest update (12% full, 33% projected) and ids tagged urgent (21%, 25%) need a scan of the whole list; owner lookups were 100% in all arms; max size 54, 54, 42; count failed 67, 67, 58.
- **Cost of a wrong projection:** questions about url and region (dropped fields) went from 100% to 0%.

### 3.4 Threats to validity (design, written before the runs)
- **What the probes vary.** Every probe has its own random records and question; there is one answer per probe and arm, decoding is greedy, so there is no seed variation and no model initialization, train, validation or test split, and no tuning seed (no tuning stage); the intervals come from a bootstrap over probes (tokens) and over five question types (accuracy) and do not cover other schemas, other models or real tool outputs; the arms are paired by probe, not independent draws.
- **Scope of the conclusion.** Synthetic records of 15 items, five in-schema question types, one 4-bit 7B model; the result does not cover nested or very long outputs, other formats or learned projections.
- **The projection is known in advance.** The kept fields are those the in-schema questions need; in practice the agent must guess them, and the off-schema probes show what a wrong guess costs; the in-schema comparison is therefore optimistic.
- **Token reduction is nearly fixed by design.** Six of 13 fields, minified; the long notes field and the checksum are dropped; a real output with fewer irrelevant fields would save less.
- **Five clusters.** Wide intervals for accuracy; the 2 pp margin is hard to confirm with five types if the accuracy difference is noisy.
- **Pre-registration.** Plan committed and pushed before the first final model run; hash in `experiment.yaml`.

- **Results-time caveats.** (1) With five question types the interval for accuracy is about 20 pp wide, so a 2 pp margin was out of reach from the start; the point estimate (+0.8 pp) is the useful number. (2) Two types are near the floor, so a stronger model may show an effect of the shorter output. (3) The projection was chosen with the questions known.

### 3.5 Findings registered
- **F-257 (mixed):** tokens -74.2% (C1 confirmed); accuracy +0.8 pp [-8.3, +11.7], non-inferiority not confirmed; H1 not supported.
- **F-258 (exploratory):** minifying alone changes nothing; a wrong projection costs 100% to 0%; whole-list questions near the floor.

## 4. Paper draft

**Abstract.** Tool outputs often carry fields that the task never uses. We generated JSON tool outputs of 15 records with 13 fields and seven question types, and gave a local 4-bit 7B model (Qwen2.5-7B-Instruct) the full indented JSON, the minified JSON or a projection to six fields, 432 answers in all. The projection cut the tool-output tokens by 74.2% (2975 to 769) and in-schema accuracy was 51.7% against 50.8% for the full output (+0.8 pp [-8.3, +11.7]); the 2 pp non-inferiority claim was not confirmed with five question types. Questions that needed a dropped field fell from 100% to 0%.

**Discussion.** Removing unused fields saved most of the tokens, and the model answered about as often as with the full output; the claim of no loss could not be confirmed with five question types and one small model. The whole-list questions were hard in every arm, so the shorter output did not make them easy. The sharp finding is the asymmetry: a correct projection is nearly free, a wrong one removes the answer.

**Conclusion.** H1 is not supported (C1 confirmed, C2 not): 74.2% fewer tool-output tokens, accuracy +0.8 pp [-8.3, +11.7].



## 5. Relevance score

Both dates: 2026-12-28. Scored from scratch for this experiment against the rubric anchors, re-read before scoring (N: idea common, accuracy effect not found controlled, 1.5; E: pre-registered, gate passed, non-inferiority not confirmed, 1.5; R: pinned environment and one command, no clean-clone run, 3.0; A: usable saving with a warning, 2.5; C: live topic, 3.0). Hand computation: 0.25*1.5 + 0.25*1.5 + 0.15*3.0 + 0.10*1.25 + 0.15*2.5 + 0.10*3.0 = 0.375 + 0.375 + 0.450 + 0.125 + 0.375 + 0.300 = 2.000. ERS = **2.00** (N 1.5, E 1.5, R 3.0, T 1.25, A 2.5, C 3.0).

| Criterion | Score | Justification |
|---|---|---|
| N novelty | 1.5 | The two 2026-12-28 searches (snippet-level) found practitioner write-ups on projecting response fields and on tool masking, and a preprint on token formats (TOON, TRON) that cost 9 to 14 points of accuracy; the idea is common and no controlled test of its accuracy effect was returned: 1.5. |
| E evidence | 1.5 | A pre-registered design with a passed validity gate and a separate minified arm, but non-inferiority at 2 pp is not confirmed (interval [-8.3, +11.7] over five types), the projection was chosen with the questions known, and whole-list questions were near the floor: 1.5. |
| R reproducibility | 3.0 | Pinned uv.lock, committed code, generated records and questions, plan pushed before the final run (commit 704eba92); one-command script; greedy decoding stable but not bit-deterministic across batches; 00:31:55 of summed run time (smoke test included); no clean-clone run and no third-party reproduction: 3.0. |
| T readiness | TRL 3 (T = 1.25) | TRL 3: a controlled test of one small model on synthetic tool outputs; not yet tried on real tool outputs or in an agent loop. |
| A applicability | 2.5 | Directly usable by anyone who wires JSON tools to small local models: three quarters of the tokens dropped with no measurable accuracy change, with the explicit warning that a wrong projection makes questions unanswerable: 2.5. |
| C timeliness | 3.0 | Tool-output bloat and token budgets for agents are a live topic in 2026 (the references came from the two searches): 3.0. |

Search queries: "tool output field projection reduce tokens JSON API response filter fields LLM agent accuracy impact token savings"; "irrelevant fields in JSON context distract LLM question answering structured data long tool outputs accuracy compact format TOON benchmark".

<!-- BEGIN:ers-validation (generated by tools/validate_ers.py) -->

### 5.1 ERS validation: WARN

`tools/validate_ers.py` run on 2026-12-28: recomputes the ERS, checks that each justification cites this experiment's own evidence, and compares the six sub-scores with the previous 5 experiments to detect carried-over scores.

| Experiment | N | E | R | TRL | T | A | C | ERS (conclusion) |
|---|---|---|---|---|---|---|---|---|
| E000058 | 2.0 | 2.5 | 3.0 | 3 | 1.25 | 2.0 | 3.0 | 2.30 |
| E000061 | 2.0 | 2.5 | 3.0 | 3 | 1.25 | 1.0 | 4.0 | 2.25 |
| E000062 | 1.5 | 2.5 | 3.0 | 3 | 1.25 | 2.5 | 3.0 | 2.25 |
| E000063 | 2.0 | 2.0 | 3.0 | 3 | 1.25 | 2.5 | 3.0 | 2.25 |
| E000064 | 1.0 | 2.5 | 3.0 | 3 | 1.25 | 3.0 | 3.0 | 2.20 |
| **E000066 (this)** | 1.5 | 1.5 | 3.0 | 3 | 1.25 | 2.5 | 3.0 | 2.00 |

- WARN: R: sentence identical to E000058: "no clean-clone run and no third-party reproduction: 3.0...."  [+3 more previous experiments]

<!-- END:ers-validation -->

## 6. References
1. Controlling tool output: a response_fields parameter (practitioner blog, 2026).
2. Tool masking: the layer MCP forgot (Towards Data Science).
3. Token-oriented formats (TOON, TRON) against JSON in agentic tool use (arXiv:2605.29676).
4. E000022 (this repository).
