"""Entry point for ``python -m repo_ghost``."""

import sys

from repo_ghost.cli import main

if __name__ == "__main__":
    sys.exit(main())