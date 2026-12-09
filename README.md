# repo-ghost

**Repo Ghost explains WHY code exists, not WHAT it does.**

Point it at a local git repo or a GitHub URL and it writes a `WHY.md` that tells a new developer:

- what is **safe to delete**
- what is **dangerous to touch**
- **why** each important file exists (who added it, when, the latest commit message, linked issues)

No LLM, no API keys, no dependencies. Just `git` history + Python's `ast` module.

## Install

Requires Python 3.10+ and `git` on your PATH.

```bash
git clone <this repo> repo-ghost
cd repo-ghost
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
# Local repo
python -m repo_ghost . --output WHY.md --top 20

# GitHub repo (shallow-cloned to a temp folder, deleted afterwards)
python -m repo_ghost https://github.com/psf/requests --output WHY.md --top 10

# Installed entry point does the same thing
repo-ghost path/to/repo --top 15

# Deep dive for a single file (functions, commits, dependents + line numbers)
python -m repo_ghost . --explain src/repo_ghost/scorer.py
```

## What's New in v2

- **Squashed History Fallback (`content_miner.py`)**: When a repo has `<= 3` commits (e.g. a squashed open-source release), `repo-ghost` infers WHY from module/class/function docstrings, top comments, and `README.md` mentions, marked `(Inferred from code, git history was squashed)`.
- **Rebalanced Ghost Score**: Scales `many-dependents` (+15 / +30 / +40), `big-file` (+10 / +20), `complexity` (+15 for >20 definitions), `central-file` (+15), and `entry-point` (-20).
- **Entry-Point & Dead-Code Detection**: Scripts (`scripts/`, `cli.py`, `main.py`, `run_*.py`, `if __name__ == "__main__"`) are no longer flagged as dead code. Unreferenced library modules are flagged `⚠️ POSSIBLE DEAD CODE`.
- **Cleaner `WHY.md` & `--explain`**: Deduplicates shared commit messages, adds `WHAT IT ACTUALLY DOES (from code)` and `OWNER`, sorts `GHOST` files first, and adds `--explain <file>`.

## AI Mode (Laptop, Ollama)

1. Install Ollama from [ollama.com](https://ollama.com)
2. Pull the 0.5B model: `ollama pull qwen2.5:0.5b`
3. Start Ollama: `ollama serve` (or `ollama run qwen2.5:0.5b` in another terminal)
4. Run Repo Ghost with `--ai`:
   ```bash
   python -m repo_ghost <repo> --ai --ai-top 10 --output WHY.md
   ```

If you don't have Ollama, just run without `--ai`, it works with templates.

Hugging Face CPU alternative (requires `transformers`):
```bash
python -m repo_ghost <repo> --ai --ai-backend hf
```

| Option | Default | Meaning |
|---|---|---|
| `path_or_url` | (required) | Local folder or git URL |
| `--output` | `WHY.md` | Where to write the report |
| `--top` | `20` | How many files to include |
| `--language` | `python` | Only `python` in v1 |

Progress is printed as it runs: `Cloning...`, `Mining git history...`, `Building import graph...`, `Scoring...`, `Writing WHY.md...`.
A folder without git history still works (scored on code structure only). A missing path or a folder with no Python files gives a clean error, not a traceback.

## Example output

```markdown
## app/db/session.py — GHOST SCORE: 85/100 [GHOST]

**WHY IT EXISTS:**
First added on 2021-02-11 by Priya. Last changed on 2023-01-04. Fix connection leak on retry. Related issues: #231, #45

**WHAT BREAKS IF YOU DELETE IT:**
- Imported by: app/api/users.py, app/api/orders.py, app/jobs/sync.py, app/models/base.py, app/cli.py and 4 more
- Total dependents: 9 files

**SAFE TO TOUCH?**
- No. High risk. Last 3 changes: "Fix connection leak on retry"; "Bump pool size"; "Add retry, closes #45". Review carefully.

**SIGNALS:** many-dependents, high-churn, no-docs, old-but-used
```

See [`examples/WHY.md`](examples/WHY.md) for a real report generated on this repo.

## Ghost Score

Every Python file gets a score from 0 to 100:

| Signal | Points | Tag |
|---|---|---|
| Imported by 5+ files | +30 | `many-dependents` |
| 15+ commits | +20 | `high-churn` |
| Comment/docstring ratio below 5% | +15 | `no-docs` |
| Unchanged for 180+ days **and** imported by 3+ files | +15 | `old-but-used` |
| 4+ different authors | +10 | `many-authors` |
| More than 500 non-blank lines | +10 | `big-file` |

The score is capped at 100.

- **GHOST** (70+): old, load-bearing, poorly understood. Don't touch without review.
- **RISKY** (40-69): check dependents first.
- **SAFE** (below 40): low dependents, low risk.

Test files are parsed (their imports count as dependents) but are not ranked.

## Development

```bash
pytest
```

## Limits (v1)

- Python only.
- Renamed files start a fresh history (no `--follow`).
- GitHub clones use `--depth 100`, so "first added" means "first seen in the last 100 commits" for old repos.