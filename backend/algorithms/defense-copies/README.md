# Defense copies: where each algorithm lives and how it works

These are **byte-identical, read-only copies** of the files that implement Bintanong's
algorithms, collected in one place for the thesis defense. They are copied from `main`;
`manifest.json` records the exact commit and each file's SHA-256.

- **Nothing here runs.** No code imports these files, and the hyphenated folder names mean a
  normal `import` statement cannot reach them. The application, tests and benchmarks use the
  originals listed below.
- **Do not edit these copies.** Change the original, then refresh:

```powershell
python -B backend/algorithms/defense-copies/sync_copies.py            # copy again from main
python -B backend/algorithms/defense-copies/sync_copies.py --check    # exit 1 if a copy is stale
```

Run `--check` before the defense. If it passes, every file here is exactly the code on `main`.
Line numbers below are the same in the copy and the original.

Owner decision, 1 December 2026 (`plans/owner-decisions-ledger.md`): copies are allowed here
as a temporary exception to the AGENTS.md "one source, no copies" rule.

## Request flow (show this first)

```
student message
  │
  ▼
01 LLM routing (prompt engineering) ── RAG / Symbolic / Hybrid, split into parts
  │
  ├── RAG ──────▶ 02 retrieval: embed question → pgvector cosine top-k → 03 add required neighbors
  ├── Symbolic ─▶ 04 Prolog: reviewed curriculum bundle + student facts → eligible / ineligible / unknown
  └── Hybrid ───▶ both at once
  │
  ▼
05 orchestration: checks release, routes, collects evidence
  │
  ▼
06 answer generation: drafting prompt → host validation → support check → reply with citations
```

## 01 — LLM semantic routing (prompt engineering)

The model reads the question and returns JSON in a fixed shape: the route (RAG, Symbolic or
Hybrid), the question's parts, and any operations. The host checks that JSON. The model never
supplies trusted IDs or runs anything.

| File | What to show |
| --- | --- |
| `prompt.py` | `SYSTEM_PROMPT` (line 41): the router instructions. `_WORKED_EXAMPLE` (line 21): the few-shot example. `TOPIC_INSTRUCTION` (line 286), including line 298 ("neither a Handbook nor a Citizens' Charter title alone gives a source blanket priority"). `build_messages` (line 382). `PROMPT_VERSION` (line 12). |
| `router.py` | `Router.route` (line 619): calls the model, repairs the format once, validates. |
| `combined.py` | Optional one-call profile: routing and reply style together. |
| `topic_selection.py` | Narrows the reviewed document-topic menu before routing. |
| `validation.py` | Exact alias resolution (e.g. "CC5" → "CC 5/L"); `effective_facts` (line 132) applies what-if premises. |
| `contracts.py` | Strict schema the model's JSON must match. |

This is prompt engineering at inference time: instructions, examples and validation. No model
weights are trained or changed.

## 02 — Retrieval (RAG)

| File | What to show |
| --- | --- |
| `similarity.py` | `cosine_similarity` (line 14), `normalize_l2` (line 6): the formulas. |
| `nearest_neighbors.py` | `demonstration` (line 11): runnable exact top-k example (`python -B -m backend.algorithms.nearest_neighbors`). |
| `query.py` | Encodes the question with the local SEA-LION embedding model. |
| `20261024114711_phase11_supplementary_source_reviews.sql` | `public.retrieve_context` (line 504): the live pgvector search. Lines 592–595 add required neighbors in the same query. |
| `engine.py` | `retrieve` (line 84). `_source_issue` (line 35): two editions of one document → `conflicting_sources`, never a silent winner. |
| `evidence_policy.py` | Only reviewed, release-bound chunks count as evidence. |
| `context.py` | `build_context` (line 93): fits evidence in the token budget without cutting a clause. |

## 03 — Chunk neighbors (keeping split procedures together)

| File | What to show |
| --- | --- |
| `reviewed_policy_chunks.py` | Lines 125–155: which parts need each other. Line 319: `chunk_id` hashes the chunk with its neighbors. Line 353: writes `required_neighbor_chunk_ids`. Lines 321–351: a withheld part withholds its dependents. |

At answer time, `context.py` (in 02) includes the whole group or reports `missing_required_neighbor`.

## 04 — Symbolic reasoning (Prolog)

Reviewed curriculum records are compiled into a JSON bundle. One fixed Prolog engine evaluates
it. There is no hand-written rule per course.

| File | What to show |
| --- | --- |
| `authoring.py` | The reviewed curriculum ledger: printed code, title, units, term, prerequisite, review state, source spans. |
| `compiler.py` | `compile_curriculum_review_bundle` (line 149): validates the ledger, marks gaps and holds. |
| `bundle.py` | `prepare_runtime_bundle`: strips the ledger to `{id, reviewed, rule}` per course. A blank prerequisite cell → `verified_none` (owner, 4 Nov 2026). |
| `curriculum_runtime.pl` | `run/5` (line 6), `evaluate/5` (line 25), `completion/4` (line 55), `combine/3` (line 67): all-of, any-of, co-requisite. Missing data → `unknown`, never assumed unmet or met. |
| `runtime.py` | `_invoke_worker` (line 229): sends one JSON message to a fresh worker process. `look_up` (line 362): printed facts without Prolog. |
| `_janus_worker.py` | Checks the engine hash, loads Prolog through Janus, runs one fixed goal with a time limit. |
| `course_facts.py` | Printed title, units and placement lookups (line 97, line 108). |

## 05 — Orchestration

| File | What to show |
| --- | --- |
| `orchestrator.py` | `run` (line 144): release pin → routing → evidence. `reason` (line 307): symbolic operations. Line 382: Hybrid runs retrieval and Prolog in parallel. Lines 49–52: the overdue-fine Charter-first fetch. |
| `integration.py` | `assemble` (line 17): combines evidence, keeping unknown separate from unmet. |

## 06 — Answer generation, validation and the support check

| File | What to show |
| --- | --- |
| `prompt.py` | `DRAFT_PROMPT` (line 9): write only from supplied evidence, cite every claim, never invent fees, offices or dates. `SUPPORT_PROMPT` (line 26): a second pass checks each claim against its cited source. |
| `evidence.py` | `prepare` (line 109): builds the evidence package the model may use. |
| `understanding.py` | Binds each question part to its evidence and checks coverage. |
| `part_answers.py` | One required answer slot per question part. |
| `generator.py` | `Generator.generate` (line 125): draft → validate → one repair → support check → final validation. |
| `validation.py` | `validate_draft` (line 7), `validate_support` (line 24), `validate_final` (line 35): deterministic host checks. |
| `fee_precedence.py` | The one Charter-over-Handbook case: the overdue library fine (owner, 2 Nov 2026). |

## Not included

- `bintanong_generation/guard.py` is an unselected experiment (it failed multilingual quality
  checks) and is left out so it is not mistaken for part of the answer path.
- Models, model weights, datasets, review evidence and private inputs are never copied into Git.
