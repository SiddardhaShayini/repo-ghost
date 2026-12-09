# Repo Ghost Report for HERM4AI

Generated on 2026-12-09 10:23

Top 20 riskiest files. Sorted by Ghost Score descending.

| File | Score | Risk | Dependents | Last Change |
|---|---|---|---|---|
| `src/herm4ai/models.py` | 45 | RISKY | 24 | 2026-11-05 |
| `src/herm4ai/engine.py` | 40 | RISKY | 20 | 2026-11-05 |
| `src/herm4ai/baselines.py` | 30 | SAFE | 5 | 2026-11-05 |
| `src/herm4ai/working_memory.py` | 30 | SAFE | 5 | 2026-11-05 |
| `src/herm4ai/dashboard.py` | 15 | SAFE | 2 | 2026-11-05 |
| `scripts/build_paper_docx.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_notebook.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase4_notebook.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase5_notebook.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/create_gpu_phase6_notebook.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/generate_ai_observatory.py` | 15 | SAFE | 0 | 2026-11-05 |
| `scripts/build_realworld_benchmark.py` | 10 | SAFE | 0 | 2026-11-05 |
| `src/herm4ai/agent.py` | 0 | SAFE | 4 | 2026-11-05 |
| `src/herm4ai/procedural.py` | 0 | SAFE | 3 | 2026-11-05 |
| `src/herm4ai/consolidation.py` | 0 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/evaluator.py` | 0 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/explainability.py` | 0 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/observability.py` | 0 | SAFE | 2 | 2026-11-05 |
| `src/herm4ai/graph_viz.py` | 0 | SAFE | 1 | 2026-11-05 |
| `scripts/generate_benchmark_data.py` | 0 | SAFE | 0 | 2026-11-05 |

---

## src/herm4ai/models.py — GHOST SCORE: 45/100 [RISKY]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/herm\_cli.py, scripts/run\_associative\_benchmark.py, scripts/run\_consolidation\_benchmark.py, scripts/run\_conversational\_benchmark.py, scripts/run\_explainability\_benchmark.py and 19 more
- Total dependents: 24 files

**SAFE TO TOUCH?**
- Careful. Check dependents first.

**SIGNALS:** many-dependents, no-docs

---

## src/herm4ai/engine.py — GHOST SCORE: 40/100 [RISKY]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/herm\_cli.py, scripts/run\_associative\_benchmark.py, scripts/run\_consolidation\_benchmark.py, scripts/run\_evaluation.py, scripts/run\_explainability\_benchmark.py and 15 more
- Total dependents: 20 files

**SAFE TO TOUCH?**
- Careful. Check dependents first.

**SIGNALS:** many-dependents, big-file

---

## src/herm4ai/baselines.py — GHOST SCORE: 30/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_associative\_benchmark.py, scripts/run\_conversational\_benchmark.py, scripts/run\_evaluation.py, scripts/run\_realworld\_benchmark.py, tests/test\_baselines.py
- Total dependents: 5 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** many-dependents

---

## src/herm4ai/working\_memory.py — GHOST SCORE: 30/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_procedural\_benchmark.py, src/herm4ai/agent.py, src/herm4ai/procedural.py, tests/test\_procedural\_execution.py, tests/test\_working\_memory.py
- Total dependents: 5 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** many-dependents

---

## src/herm4ai/dashboard.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/generate\_dashboard.py, tests/test\_observability.py
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/build\_paper\_docx.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/create\_gpu\_notebook.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/create\_gpu\_phase4\_notebook.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/create\_gpu\_phase5\_notebook.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/create\_gpu\_phase6\_notebook.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/generate\_ai\_observatory.py — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** no-docs

---

## scripts/build\_realworld\_benchmark.py — GHOST SCORE: 10/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** big-file

---

## src/herm4ai/agent.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_conversational\_benchmark.py, scripts/run\_procedural\_benchmark.py, tests/test\_agent.py, tests/test\_procedural\_execution.py
- Total dependents: 4 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/procedural.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_procedural\_benchmark.py, src/herm4ai/agent.py, tests/test\_procedural\_execution.py
- Total dependents: 3 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/consolidation.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_consolidation\_benchmark.py, tests/test\_consolidation\_replay.py
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/evaluator.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_evaluation.py, scripts/run\_realworld\_benchmark.py
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/explainability.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_explainability\_benchmark.py, tests/test\_explainability.py
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/observability.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/herm\_cli.py, tests/test\_memory\_lifecycle.py
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## src/herm4ai/graph\_viz.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: scripts/run\_associative\_benchmark.py
- Total dependents: 1 file

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none

---

## scripts/generate\_benchmark\_data.py — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
First added on 2026-11-05 by Siddardha Shayini. Last changed on 2026-11-05. feat: initial open source release of HERM4AI with published paper, benchmarks, and GPU notebooks. Related issues: None found

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing inside this repo (entry point, script, or possibly dead code)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**SIGNALS:** none
