# Repo Ghost Report for HERM4AI

Generated on 2026-12-09 12:29

Top 20 riskiest files. Sorted by Ghost Score descending.

**Shared commits across multiple files:**
- `feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks` (20 files)

| File | Score | Risk | Dependents | Last Change |
|---|---|---|---|---|
| `src/herm4ai/engine.py` | 75 | GHOST | 20 | 2026-11-05 |
| `src/herm4ai/models.py` | 68 | RISKY | 24 | 2026-11-05 |
| `src/herm4ai/working_memory.py` | 30 | SAFE | 5 | 2026-11-05 |
| `src/herm4ai/baselines.py` | 10 | SAFE | 5 | 2026-11-05 |
| `src/herm4ai/agent.py` | 8 | SAFE | 4 | 2026-11-05 |
| `src/herm4ai/procedural.py` | 36 | SAFE | 3 | 2026-11-05 |
| `src/herm4ai/consolidation.py` | 4 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/dashboard.py` | 4 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/evaluator.py` | 4 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/explainability.py` | 4 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/observability.py` | 4 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/graph_viz.py` | 2 | SAFE | 1 | 2026-11-05 |
| `scripts/build_paper_docx.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/build_realworld_benchmark.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_notebook.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase4_notebook.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase5_notebook.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase6_notebook.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/generate_ai_observatory.py` | 0 | SAFE | 0 | 2026-11-05 |
| `scripts/generate_benchmark_data.py` | 0 | SAFE | 0 | 2026-11-05 |

---

## `src/herm4ai/engine.py` — GHOST SCORE: 75/100 [GHOST]

**WHY IT EXISTS:**
Module: src/herm4ai/engine.py. Used by `scripts/herm_cli.py`, `scripts/run_associative_benchmark.py`. README note: │ ├── engine.py # Valid-time declarative memory engine │ ├── working_memory.py # 7-slot salience-gated buffer (Miller's Law). (Inferred from code, git history was squashed — 2 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: HERMMemoryEngine. Functions: __init__(), _init_db(), reset().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/herm_cli.py`, `scripts/run_associative_benchmark.py`, `scripts/run_consolidation_benchmark.py`, `scripts/run_evaluation.py`, `scripts/run_explainability_benchmark.py` and 15 more
- Total dependents: 20 files

**SAFE TO TOUCH?**
- No. High risk. Last 3 changes: "feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks". Review carefully.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, core-type-file, central-file, big-file, complex

---

## `src/herm4ai/models.py` — GHOST SCORE: 68/100 [RISKY]

**WHY IT EXISTS:**
Module: src/herm4ai/models.py. Used by `scripts/herm_cli.py`, `scripts/run_associative_benchmark.py`. README note: │ ├── models.py # Core data models and memory enums │ ├── baselines.py # BM25 & Stateless reference implementations. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: MemoryStatus, ConsolidationTier, EventType. Functions: to_dict().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/herm_cli.py`, `scripts/run_associative_benchmark.py`, `scripts/run_consolidation_benchmark.py`, `scripts/run_conversational_benchmark.py`, `scripts/run_explainability_benchmark.py` and 19 more
- Total dependents: 24 files

**SAFE TO TOUCH?**
- Careful. Check dependents first.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, central-file, complex

---

## `src/herm4ai/working_memory.py` — GHOST SCORE: 30/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/working_memory.py. Used by `scripts/run_procedural_benchmark.py`, `src/herm4ai/agent.py`. README note: │ ├── working_memory.py # 7-slot salience-gated buffer (Miller's Law) │ ├── agent.py # Conversational agent & procedural integration. (Inferred from code, git history was squashed — 4 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: WorkingSlot, WorkingMemoryBuffer. Functions: to_dict(), __init__(), clear().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_procedural_benchmark.py`, `src/herm4ai/agent.py`, `src/herm4ai/procedural.py`, `tests/test_procedural_execution.py`, `tests/test_working_memory.py`
- Total dependents: 5 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, central-file, complex

---

## `src/herm4ai/baselines.py` — GHOST SCORE: 10/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/baselines.py. Used by `scripts/run_associative_benchmark.py`, `scripts/run_conversational_benchmark.py`. README note: │ ├── baselines.py # BM25 & Stateless reference implementations │ ├── dashboard.py # Observability dashboard generator. (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: StatelessBaseline, NaiveRetrievalBaseline. Functions: __init__(), reset(), ingest().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_associative_benchmark.py`, `scripts/run_conversational_benchmark.py`, `scripts/run_evaluation.py`, `scripts/run_realworld_benchmark.py`, `tests/test_baselines.py`
- Total dependents: 5 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents

---

## `src/herm4ai/agent.py` — GHOST SCORE: 8/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/agent.py. Used by `scripts/run_conversational_benchmark.py`, `scripts/run_procedural_benchmark.py`. README note: │ ├── agent.py # Conversational agent & procedural integration │ ├── consolidation.py # Sleep-phase replay & compaction (CLS theory). (Inferred from code, git history was squashed — 4 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: HERMConversationalAgent. Functions: __init__(), observe_fact(), observe_relation().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_conversational_benchmark.py`, `scripts/run_procedural_benchmark.py`, `tests/test_agent.py`, `tests/test_procedural_execution.py`
- Total dependents: 4 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents

---

## `src/herm4ai/procedural.py` — GHOST SCORE: 36/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/procedural.py. Used by `scripts/run_procedural_benchmark.py`, `src/herm4ai/agent.py`. README note: │ ├── procedural.py # ACT-R condition-action production rules │ ├── explainability.py # Q-MIA counterfactual attribution engine. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: ProceduralExecutionEngine. Functions: __init__(), _register_default_actions(), register_custom_action().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_procedural_benchmark.py`, `src/herm4ai/agent.py`, `tests/test_procedural_execution.py`
- Total dependents: 3 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, central-file, big-file, complex

---

## `src/herm4ai/consolidation.py` — GHOST SCORE: 4/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/consolidation.py. Used by `scripts/run_consolidation_benchmark.py`, `tests/test_consolidation_replay.py`. README note: │ ├── consolidation.py # Sleep-phase replay & compaction (CLS theory) │ ├── procedural.py # ACT-R condition-action production rules. (Inferred from code, git history was squashed — 2 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: MemoryConsolidationEngine. Functions: __init__(), simulate_sleep_cycle(), get_consolidation_metrics().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_consolidation_benchmark.py`, `tests/test_consolidation_replay.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/herm4ai/dashboard.py` — GHOST SCORE: 4/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/dashboard.py. Used by `scripts/generate_dashboard.py`, `tests/test_observability.py`. README note: │ ├── dashboard.py # Observability dashboard generator │ └── evaluator.py # Benchmark evaluation harness. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: generate_html_dashboard().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/generate_dashboard.py`, `tests/test_observability.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/herm4ai/evaluator.py` — GHOST SCORE: 4/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/evaluator.py. Used by `scripts/run_evaluation.py`, `scripts/run_realworld_benchmark.py`. README note: │ └── evaluator.py # Benchmark evaluation harness ├── tests/ # 36 Unit Tests (100% Passing). (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: evaluate_system_on_benchmark().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_evaluation.py`, `scripts/run_realworld_benchmark.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/herm4ai/explainability.py` — GHOST SCORE: 4/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/explainability.py. Used by `scripts/run_explainability_benchmark.py`, `tests/test_explainability.py`. README note: │ ├── explainability.py # Q-MIA counterfactual attribution engine │ ├── models.py # Core data models and memory enums. (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: MemoryAttribution, ExplainabilityAuditReport, ExplainabilityAuditEngine. Functions: to_dict(), format_text_report(), __init__().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_explainability_benchmark.py`, `tests/test_explainability.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/herm4ai/observability.py` — GHOST SCORE: 4/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/observability.py. Used by `scripts/herm_cli.py`, `tests/test_memory_lifecycle.py`. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: render_provenance_timeline().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/herm_cli.py`, `tests/test_memory_lifecycle.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/herm4ai/graph_viz.py` — GHOST SCORE: 2/100 [SAFE]

**WHY IT EXISTS:**
Module: src/herm4ai/graph_viz.py. Used by `scripts/run_associative_benchmark.py`. (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: export_mermaid_graph(), export_interactive_html_graph(), node_id().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `scripts/run_associative_benchmark.py`
- Total dependents: 1 file

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `scripts/build_paper_docx.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/build_paper_docx.py. (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: style_table(), build_paper_docx(), flush_table().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

## `scripts/build_realworld_benchmark.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/build_realworld_benchmark.py. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: main().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** big-file, entry-point

---

## `scripts/create_gpu_notebook.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/create_gpu_notebook.py. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: create_gpu_notebook().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

## `scripts/create_gpu_phase4_notebook.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/create_gpu_phase4_notebook.py. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: create_phase4_gpu_notebook().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

## `scripts/create_gpu_phase5_notebook.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/create_gpu_phase5_notebook.py. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: create_phase5_gpu_notebook().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

## `scripts/create_gpu_phase6_notebook.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/create_gpu_phase6_notebook.py. (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: create_phase6_gpu_notebook().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** big-file, entry-point

---

## `scripts/generate_ai_observatory.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/generate_ai_observatory.py. README note: │ └── generate_ai_observatory.py ├── data/ # Benchmark datasets (Synthetic & Real-World). (Inferred from code, git history was squashed — 1 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: generate_observatory().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** big-file, entry-point

---

## `scripts/generate_benchmark_data.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Script: scripts/generate_benchmark_data.py. (Inferred from code, git history was squashed — 2 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Functions: generate_benchmark_splits(), create_case().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

Template mode (no AI)
