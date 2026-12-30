# Reliability Assessment of Computational Materials Screening Workflows

**Official code, frozen evaluation manifests, and reproducibility package for:**

> **Reliability Assessment of Computational Materials Screening Workflows: Execution Verification, Local-Estimator Benchmarks, and Abstention Trade-offs**  
> Yijia Shang¹,#, Jiaqi Lu¹,#, Daqian Yang¹,#, Zhenyu Wang¹,\*, Xiang Jing¹, Zhiqiang Li²,\*, and Lixiang Zhang²  
> ¹ School of Software and Microelectronics, Peking University, Beijing 102600, China  
> ² 13th Research Institute of CETC, Shijiazhuang 050051, P.R. China  
> *Target journal:* *Computational Materials Science*  
> *Correspondence:* Prof. Zhenyu Wang (`zw@ss.pku.edu.cn`), Prof. Zhiqiang Li (`lizq@cetc13.cn`)

---

## Overview

Computational materials screening relies not only on property-model accuracy, but also on correct task parsing, canonical property routing, material-record identity, candidate ranking, and abstention decisions. This repository accompanies a **workflow-reliability and negative-results benchmark study** that isolates and quantifies those components across Materials Project (MP), BoltzTraP, and JARVIS computational references under strict reduced-composition isolation.

### Key Empirical Findings

| Evaluation Dimension | Cohort | Primary Result |
| --- | --- | --- |
| **Execution verification** (controlled replay) | Retrospective MP (52 pools, 156 tasks) | Typed execution contract recovers F1 from **0.1432** (fixed agent, failure 0.1026, evidence 0.7628) to **0.2427** (contract-only, failure 0.0000, evidence 1.0000; `+0.0182` vs. static 0.2246, 95% CI: `0.0000` to `+0.0438`). Complete v1 (**0.2371**) does not significantly outperform static, prompt-only (0.2216), or contract-only controls. |
| **Risk–coverage trade-offs** (pool quantile gate) | Archive-unseen MP confirmation (60 pools, 180 tasks, 1,680 compositions) | Quantile-gated v2 drops F1 to **0.1462** vs. v1 **0.2515** (`-0.1054`) while raising empty-pool rejection to **0.9800** (`+0.3200`), associated with both higher false rejection (**0.4350** vs. 0.0811) and lower accepted-only F1 (**0.2196** vs. 0.2623). For the stronger 30k predictor, risk gating drops F1 to **0.1084** vs. hard-cutoff **0.2948** (`-0.1864`), associated primarily with false rejection (**0.6444** vs. 0.1500) while accepted-only F1 remains statistically indistinguishable (**0.3206** vs. 0.3348). |
| **Predictor accuracy vs. gated decisions** | Archive-unseen MP confirmation (1,680 compositions) | The stronger 30,000-composition predictor lowers band-gap MAE (**0.8077 → 0.6040 eV**) and hull-energy MAE (**0.1018 → 0.0720 eV/atom**), reduces joint-constraint FNR (**0.6772 → 0.5406**), and achieves nominal 90% split-conformal coverage (**0.9280** gap, **0.9202** hull), yet its risk-gated policy still underperforms the base hard-cutoff baseline (0.1084 vs. 0.1859). |
| **Local-estimator benchmarks** (rank-only kNN & kernel) | MP confirmation (60 pools) & JARVIS transfer (36,200 compositions, 3,247 pools) | Uniform-weight kNN (`k = 31`, 920-comp bank, `select`-tuned) yields MP rank-only F1 = **0.2614** (numerically close to but not policy-matched with gated v1 0.2515) and significantly outperforms both raw hard ranking and the experience heuristic on JARVIS at **K = 1** (**0.2039** vs. 0.1746 and 0.1727) and **K = 3** (**0.3311** vs. 0.2618 and 0.3038). |
| **Structure-linked error attribution** | Archived MP CIFs (`spglib`, `symprec = 0.01 Å`) | Four post-evaluation computational-reference cases (`As2S3` mp-641, `InSbSe3` mp-1212011, `B3O6Sm` mp-11709, `K3TmV2O8` mp-1104265) trace hard-cutoff misses to stability, band-gap, hole-mass, and combined gap/hull thresholds. |

---

## Repository Layout

```text
materials-screening-reliability/
├── README.md                       # Study overview, quickstart, and provenance guide
├── LICENSE                         # MIT License (repository code)
├── LICENSE_DATA_NOTES.md           # Upstream MP / BoltzTraP / JARVIS license terms
├── CITATION.cff                    # Machine-readable citation metadata
├── requirements.txt                # Verified Python package versions (CPU-only)
├── table_to_script_mapping.md      # End-to-end provenance table (Tables 1–7, S1–S16, Figs 1–7)
├── src/
│   ├── scorer.py                   # Frozen tie-aware Top-K evaluator & pool-paired bootstrap
│   ├── execution_contract.py       # Typed execution-contract checks (6 semantic checks, canonical routes)
│   ├── policy_engine.py            # Local empirical feasibility estimator, utility ordering & quantile gate
│   ├── reproduce_from_release.py   # Standalone CPU script verifying Tables 1–6, risk-coverage, kNN & audits
│   ├── plot_figures.py             # Standalone CPU script regenerating Figures 1–7 (PDF + 300 dpi PNG)
│   └── run_full_pipeline.py        # Full recomputation script (for users with complete upstream raw archives)
├── policies/
│   ├── execution_contract_schema.json  # Formal schema of the 6 execution-contract checks & routes
│   ├── v2_base_policies/               # 5 frozen v2 base-predictor policy JSONs + search histories
│   ├── v2_strong_policies/             # 5 frozen v2 stronger-predictor policy JSONs + search histories
│   ├── delivery_manifest.json          # Stage 5 frozen delivery manifest
│   ├── null_pool_manifest.json         # Deterministic 28-candidate null-pool manifest
│   └── strong_training_manifest.json   # 30,000-composition training-split manifest
├── data/
│   ├── dataset_manifest.csv        # Archive timestamps, counts, and SHA-256 hashes (MP, BoltzTraP, JARVIS)
│   ├── exclusion_audit.json        # 13-check reduced-composition zero-overlap audit (all_zero_overlap = True)
│   ├── sec51_baseline.json         # Historical test-split predictor & representation-sensitivity diagnostics
│   ├── retrospective_pools/        # Processed retrospective 52-pool task & reference manifests
│   ├── retrospective_results/      # Archived retrospective scored outputs & JARVIS scaling table
│   ├── mp_confirmation/            # Processed 60-pool MP confirmation tasks, labels, predictions & attribution
│   └── structure_cases_cifs/       # Four public MP CIFs (CC BY 4.0) for Figure 7 3D rendering
├── results/                        # Verified CSV/JSON outputs backing Tables 1–6 and Tables S7, S13–S16
├── figures/                        # Publication-ready Figures 1–7 (vector PDF + 300 dpi PNG)
└── docs/
    └── Supplementary_Information.md    # Complete Supplementary Tables S1–S16
```

---

## Quickstart (CPU-Only; No GPU or Live LLM API Required)

All verification checks and figure rendering run deterministically on standard CPU hardware in under 30 seconds using cached outputs bundled in this repository.

```bash
# 1. Clone and install dependencies
git clone https://github.com/garrett93722/materials-screening-reliability.git
cd materials-screening-reliability
pip install -r requirements.txt

# 2. Verify Tables 1–6, risk–coverage decomposition, matched kNN/kernel baselines,
#    contract-only vs. static CI, split-conformal calibration, and 13 zero-overlap checks
python src/reproduce_from_release.py

# 3. Regenerate all 7 publication figures (vector PDF + 300 dpi PNG in figures/)
python src/plot_figures.py
```

### Upstream Raw Data Retrieval (Optional Full End-to-End Recomputation)

To re-run raw feature extraction or end-to-end recomputation from upstream databases (`src/run_full_pipeline.py`), obtain the source archives directly from their providers and verify SHA-256 digests against `data/dataset_manifest.csv`:

1. **Materials Project (MP):** https://materialsproject.org (archived snapshot: 210,579 raw / 200,484 filtered records; 150,200 reduced compositions).
2. **BoltzTraP Electronic Transport Archive:** Ricci et al. (2017), *Scientific Data* 4:170085 (8,924 records / 7,380 reduced compositions at 300 K, $10^{18}\,\text{cm}^{-3}$).
3. **JARVIS-DFT 3D (2022-12-12 snapshot):** https://jarvis.nist.gov / Figshare record `38521619` (75,993 raw / 36,200 filtered compositions across 3,247 pools).

Trained HGBR model weight files are available from the corresponding authors upon reasonable request.

---

## Compatibility Note on Archived Internal Identifiers

To preserve exact byte-level fidelity with frozen pre-evaluation scored outputs (`data/retrospective_results/stage4_main_comparison.csv`, `data/retrospective_results/all_scored_rows.json`, and `results/retrospective_pairwise_matrix.csv`), original internal method strings inside archived result files are retained unaltered and mapped to the manuscript's functional policy names as follows:

| Archived Internal Key | Functional Name in Manuscript |
| --- | --- |
| `fixed_agent` | Fixed agent |
| `naive_rsi_failure_driven` | Failure-driven search |
| `generic_search` | Generic search |
| `prompt_only` | Prompt-only |
| `static` | Static workflow |
| `ours_level1_contract_rsi` | Contract-only policy |
| `ours_level2_memory_rsi_no_contract` | Memory policy without contract |
| `ours_two_level_rsi_no_abstain` | Contract + experience, no abstention |
| `ours_two_level_rsi` | Complete v1 policy |

All evaluation metrics, statistical tests, and conclusions follow the workflow-reliability framing documented in the manuscript.

---

## Citation & Contact

If you use this benchmark protocol, manifests, or code, please cite the accompanying manuscript (see `CITATION.cff`). For questions or requests for trained model files, please contact Prof. Zhenyu Wang (`zw@ss.pku.edu.cn`) or Prof. Zhiqiang Li (`lizq@cetc13.cn`).
