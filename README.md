# radlex-order-harmonizer

[![CI](https://github.com/AKaturu/radlex-order-harmonizer/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AKaturu/radlex-order-harmonizer/actions/workflows/ci.yml)
[![Desktop/native release](https://github.com/AKaturu/radlex-order-harmonizer/actions/workflows/release.yml/badge.svg)](https://github.com/AKaturu/radlex-order-harmonizer/actions/workflows/release.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Map local radiology procedure names to standardized RadLex Playbook identifiers.**

[![radlex-order-harmonizer demo](docs/assets/demo.gif)](https://cdn.jsdelivr.net/gh/AKaturu/radlex-order-harmonizer@main/docs/assets/demo.mp4)

[Play the full demo video](https://cdn.jsdelivr.net/gh/AKaturu/radlex-order-harmonizer@main/docs/assets/demo.mp4)

Hospitals often have local procedure names that drift from standard terminology. This makes analytics, protocol review, migration, and cross-site reporting harder. This project creates transparent RadLex Playbook candidate mappings that can be reviewed by radiology operations, informatics, and quality teams.

## Evidence Status

| Evidence | Status |
|---|---|
| Unit and integration tests | Complete |
| Synthetic end-to-end evaluation | Complete |
| Public-data evaluation | Not completed |
| Independent expert review | Not completed |
| Institutional validation | Not completed |
| Prospective clinical validation | Not completed |

This software is a research prototype and is not intended for independent clinical decision-making.

## Capabilities

- Downloads and caches the RadLex Playbook CSV from RSNA
- Normalizes local procedure names (expands abbreviations, detects modality/anatomy/contrast/laterality)
- Three-tier matching: exact, token-overlap, and fuzzy (rapidfuzz)
- Exports top candidates with confidence scores and matching strategy
- Streamlit dashboard for interactive mapping review
- Human adjudication import (accept/reject candidate mappings)

## Quick Start

```bash
pip install -e ".[app]"
radlex-harmonize demo --output outputs/demo --n 50 --seed 42
radlex-harmonize serve
```

## Data Source

RadLex Playbook is provided by the [Radiological Society of North America (RSNA)](https://www.rsna.org/practice-tools/data-tools-and-standards/radlex-radiology-lexicon). This tool downloads the complete Playbook CSV from `https://api3.rsna.org/radlex/v1/createCsv?csvType=new`. Review the [RadLex License](http://www.rsna.org/uploadedFiles/RSNA/Content/Informatics/RadLex_License_Agreement_and_Terms_of_Use_V2_Final.pdf) before redistributing derived data.

## Input CSV Format

The `match` command requires one text column, named `local_name` by default:

```csv
local_name
CT Abdomen with and without contrast
MR brain without contrast
Chest x-ray two views
```

Use `--name-column` when the source column has a different name. Match output
uses `suggested_*` fields for the algorithm's top candidate. All `selected_*`
fields remain empty while `adjudication` is `pending`; the `adjudicate` command
copies the suggestion into `selected_*` only when the review column is true.

```bash
radlex-harmonize match --csv local_orders.csv --output outputs/match
# Add an accept column to matching_results.csv, then:
radlex-harmonize adjudicate --csv matching_results.csv --output outputs/adjudicated
```

## Limitations

- This tool is intended for terminology review, research, and quality improvement workflows
- It does not replace human adjudication
- Should not automatically overwrite production order dictionaries without institutional review
- Validate matching against institution-specific order dictionaries before operational use

## Releases

Download the current Windows, macOS, or Linux archive from the [Releases page](https://github.com/AKaturu/radlex-order-harmonizer/releases). SHA-256 checksum sidecars are attached to the release assets.

## Documentation

| Topic | File |
|---|---|
| Release steps | [docs/release.md](docs/release.md) |
| Demo media generation | [docs/demo-media.md](docs/demo-media.md) |
| Input CSV format and output fields | [Input CSV Format](#input-csv-format) |
| Contribution guide | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Security reporting | [SECURITY.md](SECURITY.md) |

## License

MIT. See [LICENSE](LICENSE).
