# Contributing to heading-outline

Thanks for helping out.

## Development setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy && pytest
```

All four must pass; CI runs them on Python 3.11, 3.12 and 3.13. Tests never touch the network.

## Pull requests

- One change per PR, with a test.
- Update `CHANGELOG.md` under *Unreleased*.
- Keep the library dependency-free.

## Good first issues

- Scan directories recursively
- Compare the H1 with the <title> and report big differences
- Add Markdown output for the tree
- Add SARIF output
- Detect headings faked with bold paragraphs
- Support role=heading with aria-level
- Add a pre-commit hook
- Bangla message translations
