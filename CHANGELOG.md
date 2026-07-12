# Changelog

## Unreleased

- Upgraded CI and release workflows to Node 24-compatible immutable action revisions.
- Pinned every GitHub Action dependency to an immutable commit SHA.
- Added a distribution-metadata contract test to prevent package-version drift.
### Fixed
- Keep algorithmic `suggested_*` candidates separate from adjudicated `selected_*` mappings
- Keep the dashboard CSV download control available after Streamlit reruns
- Add the documented input CSV and output-field workflow
- Use installed-package imports so the released Streamlit serve command starts reliably
- Load accepted Playbook data from a configurable cache and show actionable load failures

### Added
- End-to-end tests for demo, match, adjudicate, and serve CLI commands
- Streamlit AppTest coverage, PEP 561 metadata, and Python 3.13 CI coverage

## 0.1.0 - 2026-06-28

### Added
- RadLex Playbook CSV download from RSNA with local caching
- Local procedure-name normalization (abbreviation expansion, modality/anatomy/contrast/laterality detection)
- Three-tier matching: exact, token-overlap, and fuzzy (rapidfuzz)
- Confidence scoring and ranked candidate export
- Synthetic local procedure name generator for demos and regression tests
- CLI commands (demo, match, adjudicate, serve)
- Streamlit dashboard for interactive mapping review
- Human adjudication import (accept/reject candidate mappings)
- Native desktop release packaging (Windows, macOS, Linux)
- GitHub Actions CI (lint, type check, test, demo smoke)
- Full test suite (data loader, normalizer, matcher, reporter, synthetic data)
- Reproducible README demo media generation
