# heading-outline

[![CI](https://github.com/saizul/heading-outline/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/heading-outline/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/heading-outline?sort=semver)](https://github.com/saizul/heading-outline/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/heading-outline?style=social)](https://github.com/saizul/heading-outline/stargazers)

**See your page the way screen readers and search engines do: a clean heading tree, with every structural mistake flagged.**

Headings are the table of contents that screen readers navigate by and that search engines and AI answer engines use to find the section that answers a question. Page builders make it easy to pick a heading level for its size instead of its meaning, which leaves pages with three H1s, an H2 jumping to H4, or empty headings used as spacers. `heading-outline` prints the real outline and checks it.

## Checks

- **Errors:** no visible headings, no H1, empty headings, empty `<title>`
- **Warnings:** more than one H1 (unless `--allow-multiple-h1`), H1 not first, skipped levels (H2 to H4), H1/H2 longer than `--max-length`, duplicate headings at the same level, ALL-CAPS headings, missing `<title>`

Hidden headings (`hidden`, `aria-hidden="true"`) are ignored, image `alt` inside a heading counts as its text, and `<script>`/`<style>` content is skipped.

## Quick start

```bash
heading-outline index.html --tree
heading-outline dist/*.html --strict
curl -s https://example.com/ | heading-outline - --tree
```

```text
index.html: 4 heading(s), 0 error(s), 1 warning(s)
H1 Guide
  H2 Setup
      H4 Install
  line 3 skipped-level: H2 jumps to H4; use H3
```

```python
from heading_outline import outline

o = outline(html)
print(o.tree())
```

## Exit codes

`0` no errors, `1` errors (or warnings with `--strict`), `2` unreadable input.

## Install

```bash
pip install git+https://github.com/saizul/heading-outline@v0.1.0
```

Python 3.11+, no runtime dependencies. Wheels and an sdist are attached to each [GitHub release](https://github.com/saizul/heading-outline/releases).

## Roadmap and good first issues

- Scan directories recursively
- Compare the H1 with the <title> and report big differences
- Add Markdown output for the tree
- Add SARIF output
- Detect headings faked with bold paragraphs
- Support role=heading with aria-level
- Add a pre-commit hook
- Bangla message translations

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: [SECURITY.md](SECURITY.md).

## License

MIT, Saizul Amin.
