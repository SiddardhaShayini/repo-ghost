# Repo Ghost Report for repo-ghost

Generated on 2026-12-09 12:01

Top 9 riskiest files. Sorted by Ghost Score descending.

**Shared commits across multiple files:**
- `Initial commit` (7 files)

| File | Score | Risk | Dependents | Last Change |
|---|---|---|---|---|
| `src/repo_ghost/git_miner.py` | 15 | SAFE | 3 | 2026-12-09 |
| `src/repo_ghost/import_graph.py` | 15 | SAFE | 3 | 2026-12-09 |
| `src/repo_ghost/content_miner.py` | 10 | SAFE | 3 | unknown |
| `src/repo_ghost/cli.py` | 15 | SAFE | 2 | 2026-12-09 |
| `src/repo_ghost/reporter.py` | 5 | SAFE | 2 | 2026-12-09 |
| `src/repo_ghost/ai_writer.py` | 0 | SAFE | 2 | unknown |
| `src/repo_ghost/scorer.py` | 0 | SAFE | 2 | 2026-12-09 |
| `src/repo_ghost/__init__.py` | 0 | SAFE | 1 | 2026-12-09 |
| `src/repo_ghost/__main__.py` | 0 | SAFE | 0 | 2026-12-09 |

---

## `src/repo_ghost/git_miner.py` — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
Mine git history with plain ``git`` subprocess calls (no GitPython). Used by `src/repo_ghost/cli.py`, `src/repo_ghost/reporter.py`. (Inferred from code, git history was squashed — 9 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: Commit, GitError. Functions: run_git(), is_git_repo(), has_commits().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `src/repo_ghost/reporter.py`, `tests/test_git_miner.py`
- Total dependents: 3 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, complex

---

## `src/repo_ghost/import_graph.py` — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
Build a local import graph for Python files using the ``ast`` module. Used by `src/repo_ghost/cli.py`, `tests/test_import_graph.py`. (Inferred from code, git history was squashed — 9 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: GraphNode, _Resolver. Functions: should_skip_dir(), is_test_file(), iter_python_files().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `tests/test_import_graph.py`, `tests/test_v2_features.py`
- Total dependents: 3 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents, complex

---

## `src/repo_ghost/content_miner.py` — GHOST SCORE: 10/100 [SAFE]

**WHY IT EXISTS:**
Extract code structure, docstrings, comments, and README context for files. Used by `src/repo_ghost/cli.py`, `src/repo_ghost/reporter.py`. README note: - **Squashed History Fallback (`content_miner.py`)**: When a repo has `<= 3` commits (e.g. a squashed open-source release), `repo-ghost` infers WHY from module/class/function docstrings, top comments, and `README.md` mentions, marked `(Inferred from code, git history was squashed)`. - **Rebalanced Ghost Score**: Scales `many-dependents` (+15 / +30 / +40), `big-file` (+10 / +20), `complexity` (+15 for >20 definitions), `central-file` (+15), and `entry-point` (-20). (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: FileContentInfo. Functions: _first_line(), read_readme_lines(), find_readme_snippet().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `src/repo_ghost/reporter.py`, `tests/test_v2_features.py`
- Total dependents: 3 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** many-dependents

---

## `src/repo_ghost/cli.py` — GHOST SCORE: 15/100 [SAFE]

**WHY IT EXISTS:**
Command-line interface for Repo Ghost. Used by `src/repo_ghost/__main__.py`, `tests/test_cli.py`. README note: - **Entry-Point & Dead-Code Detection**: Scripts (`scripts/`, `cli.py`, `main.py`, `run_*.py`, `if __name__ == "__main__"`) are no longer flagged as dead code. Unreferenced library modules are flagged `⚠️ POSSIBLE DEAD CODE`. - **Cleaner `WHY.md` & `--explain`**: Deduplicates shared commit messages, adds `WHAT IT ACTUALLY DOES (from code)` and `OWNER`, sorts `GHOST` files first, and adds `--explain <file>`. (Inferred from code, git history was squashed — 8 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: RepoGhostError. Functions: is_remote_url(), repo_name_from_source(), clone_repo().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/__main__.py`, `tests/test_cli.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** big-file, complex

---

## `src/repo_ghost/reporter.py` — GHOST SCORE: 5/100 [SAFE]

**WHY IT EXISTS:**
Render scored files into a WHY.md Markdown report. Used by `src/repo_ghost/cli.py`, `tests/test_ai_writer.py`. (Inferred from code, git history was squashed — 3 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: ScoredFile. Functions: md_escape(), format_date(), _sentence().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `tests/test_ai_writer.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** complex

---

## `src/repo_ghost/ai_writer.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Local AI WHY writer using Ollama (stdlib-only) or optional Hugging Face CPU pipeline. Used by `src/repo_ghost/cli.py`, `tests/test_ai_writer.py`. (Inferred from code, git history was squashed — 5 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: AIWriter. Functions: build_prompt(), clean_ai_output(), generate_with_hf().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `tests/test_ai_writer.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/repo_ghost/scorer.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Ghost Score: how risky a file is to touch, delete or ignore. Used by `src/repo_ghost/cli.py`, `tests/test_scorer.py`. README note: python -m repo_ghost . --explain src/repo_ghost/scorer.py ```. (Inferred from code, git history was squashed — 4 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Classes: GhostScore, SourceMetrics. Functions: _number(), risk_level_for(), calculate_ghost_score().

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`, `tests/test_scorer.py`
- Total dependents: 2 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/repo_ghost/__init__.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Repo Ghost: explains WHY code exists, not WHAT it does. Used by `src/repo_ghost/cli.py`. (Inferred from code, git history was squashed — 0 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Module-level script or configuration (no classes or functions).

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: `src/repo_ghost/cli.py`
- Total dependents: 1 file

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** none

---

## `src/repo_ghost/__main__.py` — GHOST SCORE: 0/100 [SAFE]

**WHY IT EXISTS:**
Entry point for ``python -m repo_ghost``. (Inferred from code, git history was squashed — 0 public functions)

**WHAT IT ACTUALLY DOES (from code):**
Module-level script or configuration (no classes or functions).

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: nothing (entry point - run directly, not imported)
- Total dependents: 0 files

**SAFE TO TOUCH?**
- Yes. Low dependents, recently updated.

**OWNER:** Unknown (squashed history)
**SIGNALS:** entry-point

---

Template mode (no AI)
