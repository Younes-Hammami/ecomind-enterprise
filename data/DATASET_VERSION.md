# Dataset version (fingerprint)

The raw dataset is **not** in this repository (see [DATA_DISCLOSURE.md](../DATA_DISCLOSURE.md)). This file records exactly which version every result was computed on, so it can be checked without publishing the data.

## Raw dataset (not committed)
| Field | Value |
|---|---|
| File | `data/raw/master_environmental_dataset.csv` (from the MindShift 3.0 organisers) |
| Size | 75,253,272 bytes |
| SHA-256 | `096fd68573c5d6725ec8ec45debf02b12e23a0fca4437c936789e5c64a912eb8` |
| Rows × columns | 59,926 × 109 |
| `SnapshotDate` range | 2025-09-10 → 2026-11-18 (402 distinct dates) |
| Distinct `Model` values | 82 |

## Derived file (committed)
| Field | Value |
|---|---|
| File | `data/processed/profiles.parquet` |
| Size | 2,565,904 bytes |
| SHA-256 | `b31c537fadc9a04a5b9f95a7db084007f2527c9f17529a8fcf1b5c59d828f84f` |
| Rows × columns | 59,402 × 31 |
| Built by | `python -m src.ecomind.data` from the raw file above |

## Check your copy
```powershell
Get-FileHash data\raw\master_environmental_dataset.csv -Algorithm SHA256
```
```bash
sha256sum data/raw/master_environmental_dataset.csv
```
If the hash differs, you have a different dataset version: rebuild the parquet, rerun `pytest` and the evaluations, and update this file in the same commit as the new results.
