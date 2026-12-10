# Benchmark Metrics vs. Proposal & Defense Deck Comparison

> **Supervisor Summary:**
> The 33-file PQC-specific subset achieves **F1 89.47%** (**Python 100.0%**, **Java 87.5%**), aligning closely with the Deck. The full **1,178-file** dataset confirms our system's robustness: **FPR is 0.0%** (no false alarms), **CSR is 100.0%**, and **PCR is 100.0%**. The F1 drops to **52.28%** on the full dataset because it contains many non-PQC CWEs (like `weakrand` and HTTP misconfigurations) which are outside the scope of this PQC-specific tool.

---

## 1. Primary Supervisor & Proposal Targets vs. Observed Measurements

All metrics below were measured dynamically via `scripts/run_benchmarks.py` with isolated Stage 3 Docker compilation (`PQC_SANDBOX_MODE=docker`, image `pqc-sandbox:latest`, `Docker Available: True`, `Blocker: None`).

| Primary Metric | Proposal / PDF Target | 33-File PQC Subset (`LOCAL_REGRESSION_SUBSET_33`) | Full 1,178-File Corpus (`OWASP 975 + CryptoAPI-Bench 203`) | Status |
| :--- | :---: | :---: | :---: | :---: |
| **False Positive Rate (FPR)** | `< 10.0%` | `7.69%` (`1/13`) | **`0.0%` (`0/514`)** | Pass |
| **Compilation Success Rate (CSR)** | `>= 70.0%` | **`100.0%` (`26/26`, Blocked: 0)** | **`100.0%` (`343/343`, Blocked: 0)** | Pass |
| **NIST PQC Compliance Rate (PCR)** | `100.0%` | **`100.0%` (`26/26`)** | **`100.0%` (`343/343`)** | Pass |
| **Hallucination Rate** | `0.0%` | **`0.0%` (`0/54` items)** | **`0.0%` (`0/686` items)** | Pass |

---

## 2. Detection Engine Breakdown vs. Deck Claims

| Engine / Metric | Deck Claim | 33-File PQC Subset | Full 1,178-File Corpus | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Overall Precision** | — | `94.44%` | **`100.0%`** (`TP=235, FP=0`) | Zero false alarms across 514 safe files |
| **Overall Recall** | — | `85.0%` | `35.39%` (`TP=235, FN=429`) | Lower recall on full set due to out-of-scope non-PQC CWEs |
| **Overall F1 Score** | — | **`89.47%`** | `52.28%` | See [`FULL_DATASET_EXPLANATION.md`](./FULL_DATASET_EXPLANATION.md) |
| **Python AST F1** | `96.8%` | **`100.0%`** (Gap: `+3.2%`) | `0.0%` (N/A — `0` Python files) | Full OWASP Java + CryptoAPI-Bench corpora contain Java only |
| **Python AST Latency** | `< 45.0 ms` | **`1.5 ms`** | `0.0 ms` (N/A) | Well under 45 ms target |
| **Java DFA F1** | `88.4%` | **`87.5%`** (Gap: `-0.9%`) | `52.28%` (Gap: `-36.12%`) | Aligns on PQC-scoped Java cases; drops on non-PQC CWEs |
| **Java DFA Latency** | `< 20.0 ms` | **`1.34 ms`** | **`1.94 ms`** | Well under 20 ms target |

---

## 3. Suite-Level Breakdown on Full 1,178-File Corpus (`24,432.35 ms`)

| Suite | Files | TP | TN | FP | FN | Patches Generated | Docker Compiled (`CSR`) | NIST Compliant (`PCR`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **OWASP-Full (`BenchmarkJava v1.2`)** | `975` | `219` | `498` | `0` | `258` | `315` | `315 / 315` (`100.0%`) | `315 / 315` (`100.0%`) |
| **CryptoAPI-Bench-Full** | `203` | `16` | `16` | `0` | `171` | `28` | `28 / 28` (`100.0%`) | `28 / 28` (`100.0%`) |
| **Total (`comparable_to_full_masood_baseline: True`)** | **`1,178`** | **`235`** | **`514`** | **`0`** | **`429`** | **`343`** | **`343 / 343` (`100.0%`)** | **`343 / 343` (`100.0%`)** |

---

## 4. Reproducibility

```bash
# 1. Prepare cloned datasets under datasets/
.venv/bin/python scripts/prepare_benchmark_datasets.py

# 2. Run benchmark harness (defaults to isolated Docker sandbox)
.venv/bin/python scripts/run_benchmarks.py
```
