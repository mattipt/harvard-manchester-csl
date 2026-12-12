# Changelog

All notable changes to `harvard-manchester-csl` are documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-12

### Added
- Independent, unofficial clean-room CSL 1.0.2 stylesheet (`harvard-manchester.csl`, CC-BY-SA-3.0) implementing the Harvard Manchester referencing rules across academic, legal, archival, web, media, and finance source types.
- Standalone synthetic CSL-JSON TDD test suite (`tests/test_csl.py` and `tests/fixtures/*.json`, 10 suites, 26 cases, 97 synthetic items under MIT) verified with `pandoc --citeproc` and `xmllint`, plus cross-engine `citeproc-js` (Zotero/Word) parity runner (`tests/verify_citeproc_js.mjs`).
- First-citation a/b/c year-suffix disambiguation ordering (`<key variable="citation-number"/>`) matching the published University of Manchester Harvard Guide while preserving alphabetical author/title fallback for uncited items.
- Approximate publication date (`circa: true` rendering ca.) formatting via `<term name="circa" form="short">ca.</term>` and `is-uncertain-date`.
- Anonymous newspaper handling (`article-newspaper` without `author` leads with italicised `container-title` in citations, reference list, and sort, suppressing duplicate container output).
- Optional `title-short` support on Acts of Parliament (`legislation`) enabling narrative and suppress-author legal citations alongside the default full-title behaviour.
- `composer` creator substitution on `song` and `musical_score`, `archive-place` on archival `manuscript` entries, and `authority` fallback on `report` and `thesis` for Better BibLaTeX / Typst `hayagriva` compatibility.
- Non-numeric page locator suppression (`is-numeric="locator"`) so unpaginated citations (e.g. no pagination) omit the p. prefix.
- Explicit non-elided page ranges (`page-range-format="expanded"`) and UK surname particle sorting (`demote-non-dropping-particle="never"`).
- Companion [DIVERGENCES.md](DIVERGENCES.md), [README.md](README.md) usage guides (Word / Zotero 7+/8, Typst Better BibLaTeX/Hayagriva, Pandoc), MIT/CC-BY-SA-3.0 [LICENSE](LICENSE), and GitHub Actions RelaxNG + `pandoc --citeproc` CI workflow.
