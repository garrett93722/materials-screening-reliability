# Supplementary Information

**Manuscript:** Reliability Assessment of Computational Materials Screening Workflows: Execution Verification, Local-Estimator Benchmarks, and Abstention Trade-offs
**Target journal:** *Computational Materials Science*

This Supplementary Information (Tables S1–S16) provides complete predictor diagnostics, representation-sensitivity checks, retrospective search controls, scenario breakdowns, the full retrospective pairwise bootstrap matrix, matched cross-service replay outputs, JARVIS scaling and McNemar analyses, complete chemical-family attribution, archive-unseen Materials Project (MP) risk–coverage decomposition, matched k-nearest neighbors (kNN) and Nadaraya–Watson kernel-regression baselines, split-conformal calibration diagnostics, dataset version manifests with composition-exclusion audits, and a table-to-script provenance index. All numeric values are generated programmatically from archived evaluation files without manual transcription.

## Table S1. Base predictor regression accuracy diagnostics on historical test splits

Frozen histogram gradient boosting regressors (HGBR) evaluated on each target's explicit historical test set (`data/sec51_baseline.json`). Hole-mass error is dominated by heavy-tailed large-mass outliers; `log10_mae = 0.4688` characterizes relative log-scale accuracy.

| Target | Units | Test n | MAE | RMSE | R² | 90% Interval Coverage | Median Interval Width |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Band gap | eV | 945 | 0.6119 | 0.9514 | 0.5168 | 0.8984 | 2.2497 |
| Energy above hull | eV/atom | 945 | 0.1029 | 0.2871 | 0.5504 | 0.9354 | 0.2931 |
| Hole effective mass (log10 MAE = 0.4688) | m_e | 650 | 23377.1098 | 505020.2487 | -0.0021 | 0.8969 | 129.9959 |

## Table S2. Single-target hard-threshold classification diagnostics on historical test splits

False-negative rate (FNR), false-positive rate (FPR), recall, interval threshold-crossing rate, and boundary-vicinity error rates evaluated on the frozen base predictors (`data/sec51_baseline.json`).

| Target | Threshold | Test n | True Positives | FNR | FPR | Recall | Interval Crossing Rate | Near-Boundary n | Near-Boundary Error | Far-Boundary Error |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| band gap | Band gap >= 2.5 eV | 945 | 131 | 0.5420 | 0.0393 | 0.4580 | 0.3979 | 30 | 0.5000 | 0.0962 |
| band gap | Band gap >= 3.0 eV | 945 | 90 | 0.6667 | 0.0211 | 0.3333 | 0.2529 | 25 | 0.4000 | 0.0739 |
| band gap | Band gap >= 3.5 eV | 945 | 65 | 0.8000 | 0.0011 | 0.2000 | 0.1630 | 19 | 0.4211 | 0.0486 |
| energy above hull | Hull <= 0.05 eV/atom | 945 | 579 | 0.4646 | 0.1148 | 0.5354 | 0.9471 | 49 | 0.3061 | 0.3304 |
| hole mass | Hole mass <= 2.0 m_e | 650 | 91 | 0.6484 | 0.0197 | 0.3516 | 0.5554 | 23 | 0.5652 | 0.0909 |
| hole mass | Hole mass <= 3.0 m_e | 650 | 142 | 0.5775 | 0.0276 | 0.4225 | 0.6723 | 36 | 0.4444 | 0.1303 |

## Table S3. Joint multi-constraint hard-threshold diagnostics on historical test splits

Joint-constraint false-negative rates compound across band-gap, hull-energy, and hole-mass cutoffs (`data/sec51_baseline.json`). Null entries indicate zero true positives in the subset.

| Slice and Thresholds | Test n | True Positives | Joint FNR | Joint FPR | Joint Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| `mp_pair_2.5_None` | 945 | 100 | 0.8200 | 0.0178 | 0.1800 |
| `mp_pair_3_None` | 945 | 78 | 0.8846 | 0.0092 | 0.1154 |
| `mp_pair_3.5_None` | 945 | 56 | 0.9643 | 0.0011 | 0.0357 |
| `linked_triple_2.5_2` | 511 | 11 | 1.0000 | 0.0000 | 0.0000 |
| `linked_triple_2.5_3` | 511 | 25 | 1.0000 | 0.0000 | 0.0000 |
| `linked_triple_3_2` | 511 | 5 | 1.0000 | 0.0000 | 0.0000 |
| `linked_triple_3_3` | 511 | 15 | 1.0000 | 0.0000 | 0.0000 |
| `oxygen_triple_2.5_3` | 302 | 18 | 1.0000 | 0.0000 | 0.0000 |
| `oxygen_triple_3_3` | 302 | 12 | 1.0000 | 0.0000 | 0.0000 |
| `oxygen_triple_3.5_3` | 302 | 7 | 1.0000 | 0.0000 | 0.0000 |

## Table S4. Structure representation-sensitivity audit (n = 200 sampled test structures)

Frozen band-gap predictor evaluated under atom-order permutation, wrapped uniform fractional translation, and 2 x 1 x 1 supercell repeat (`data/sec51_baseline.json`). Atom permutation and wrapped translation leave predictions invariant, whereas 2 x 1 x 1 supercell construction alters the band-gap midrank for 88.0% of tested structures.

| Transformation | Sample n | Original MAE (eV) | Transformed MAE (eV) | Delta MAE (eV) | Mean Abs Pred Change (eV) | Gap Cutoff Flip Rate | Joint Flip Rate | Midrank Change Fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Atom permutation | 200 | 0.5399 | 0.5399 | +0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Wrapped fractional translation | 200 | 0.5399 | 0.5399 | +0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 2 x 1 x 1 supercell repeat | 200 | 0.5399 | 0.5532 | +0.0133 | 0.0338 | 0.0050 | 0.0000 | 0.8800 |

## Table S5. Failure-driven search controls on the retrospective 52-pool benchmark

All-scene means across 156 tasks in 52 retrospective pools (`paper_eval/stage3/sec53_evolution.json`). The pool-paired F1 difference between failure-driven search and generic search was -0.0185 (95% CI: -0.0474 to +0.0098; n = 52 pools), confirming that unconstrained search without a typed execution contract fails to recover execution integrity.

| Control Condition | F1 | Precision | Recall | NDCG | Hard-Constraint Rate | Slot Hit | Empty-Pool Rejection | Failure Rate | Evidence Consistency |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Failure-driven search | 0.1308 | 0.1320 | 0.1386 | 0.1410 | 0.1303 | 0.0879 | 0.8950 | 0.1090 | 0.7474 |
| Generic search | 0.1493 | 0.1477 | 0.1622 | 0.1611 | 0.1359 | 0.0991 | 0.8800 | 0.1141 | 0.7436 |
| Random-target search | 0.1473 | 0.1477 | 0.1585 | 0.1588 | 0.1337 | 0.0967 | 0.8950 | 0.1103 | 0.7500 |
| Search without validation | 0.1217 | 0.1246 | 0.1272 | 0.1301 | 0.1334 | 0.0859 | 0.8550 | 0.1077 | 0.7372 |
| Prompt-only | 0.2216 | 0.2280 | 0.2333 | 0.2375 | 0.2308 | 0.1489 | 0.9150 | 0.0179 | 0.9744 |
| Fixed agent | 0.1432 | 0.1475 | 0.1512 | 0.1541 | 0.1293 | 0.0919 | 0.9250 | 0.1026 | 0.7628 |
| Static workflow | 0.2246 | 0.2311 | 0.2370 | 0.2410 | 0.2340 | 0.1504 | 0.8750 | 0.0128 | 0.9872 |
| One-shot calibration edit | 0.1084 | 0.1025 | 0.1181 | 0.1235 | 0.1201 | 0.0803 | 0.7750 | 0.1090 | 0.7308 |
| One-shot tool edit | 0.1303 | 0.1316 | 0.1401 | 0.1437 | 0.1359 | 0.0887 | 0.9300 | 0.1090 | 0.7551 |

## Table S6. Retrospective 52-pool policy performance broken down by task family (S2, S3, S6)

Scenario-stratified metrics from `data/retrospective_results/stage4_main_comparison.csv`: S2 (34 pools, 102 tasks), S3 (9 pools, 27 tasks), and S6 (9 pools, 27 tasks).

| Policy | Scenario | Pools | Tasks | F1 | Precision | Recall | NDCG | Slot Hit | Empty-Pool Rejection | Failure Rate | Evidence Consistency |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed agent | S6 | 9 | 27 | 0.1389 | 0.1667 | 0.1296 | 0.1461 | 0.0494 | 0.8000 | 0.1852 | 0.8148 |
| Fixed agent | S2 | 34 | 102 | 0.1209 | 0.1211 | 0.1345 | 0.1295 | 0.0719 | 0.9615 | 0.0882 | 0.7745 |
| Fixed agent | S3 | 9 | 27 | 0.2317 | 0.2284 | 0.2358 | 0.2551 | 0.2099 | 1.0000 | 0.0741 | 0.6667 |
| Failure-driven search | S6 | 9 | 27 | 0.1093 | 0.1259 | 0.1037 | 0.1169 | 0.0395 | 0.8000 | 0.1852 | 0.8000 |
| Failure-driven search | S2 | 34 | 102 | 0.1107 | 0.1089 | 0.1229 | 0.1188 | 0.0701 | 0.9154 | 0.0961 | 0.7569 |
| Failure-driven search | S3 | 9 | 27 | 0.2287 | 0.2254 | 0.2328 | 0.2488 | 0.2035 | 1.0000 | 0.0815 | 0.6593 |
| Generic search | S6 | 9 | 27 | 0.1489 | 0.1667 | 0.1407 | 0.1505 | 0.0568 | 0.8000 | 0.1852 | 0.7704 |
| Generic search | S2 | 34 | 102 | 0.1270 | 0.1202 | 0.1484 | 0.1410 | 0.0825 | 0.9385 | 0.0941 | 0.7686 |
| Generic search | S3 | 9 | 27 | 0.2342 | 0.2328 | 0.2358 | 0.2477 | 0.2040 | 0.7000 | 0.1185 | 0.6222 |
| Prompt-only | S6 | 9 | 27 | 0.1389 | 0.1667 | 0.1296 | 0.1461 | 0.0494 | 0.8000 | 0.0741 | 0.9259 |
| Prompt-only | S2 | 34 | 102 | 0.2056 | 0.2088 | 0.2248 | 0.2223 | 0.1284 | 0.9615 | 0.0078 | 0.9882 |
| Prompt-only | S3 | 9 | 27 | 0.3650 | 0.3617 | 0.3691 | 0.3865 | 0.3259 | 0.9000 | 0.0000 | 0.9704 |
| Static workflow | S6 | 9 | 27 | 0.1389 | 0.1667 | 0.1296 | 0.1461 | 0.0494 | 0.8000 | 0.0741 | 0.9259 |
| Static workflow | S2 | 34 | 102 | 0.2101 | 0.2136 | 0.2304 | 0.2276 | 0.1307 | 0.9615 | 0.0000 | 1.0000 |
| Static workflow | S3 | 9 | 27 | 0.3650 | 0.3617 | 0.3691 | 0.3865 | 0.3259 | 0.5000 | 0.0000 | 1.0000 |
| Contract-only policy | S6 | 9 | 27 | 0.1389 | 0.1667 | 0.1296 | 0.1461 | 0.0494 | 1.0000 | 0.0000 | 1.0000 |
| Contract-only policy | S2 | 34 | 102 | 0.2379 | 0.2410 | 0.2586 | 0.2534 | 0.1523 | 0.9615 | 0.0000 | 1.0000 |
| Contract-only policy | S3 | 9 | 27 | 0.3650 | 0.3617 | 0.3691 | 0.3837 | 0.3259 | 0.5000 | 0.0000 | 1.0000 |
| Memory policy without contract | S6 | 9 | 27 | 0.0933 | 0.0933 | 0.0933 | 0.0862 | 0.0514 | 0.8000 | 0.1852 | 0.5407 |
| Memory policy without contract | S2 | 34 | 102 | 0.0899 | 0.0764 | 0.1350 | 0.1125 | 0.0586 | 0.9692 | 0.0882 | 0.5294 |
| Memory policy without contract | S3 | 9 | 27 | 0.1901 | 0.1800 | 0.2146 | 0.2132 | 0.1788 | 1.0000 | 0.0741 | 0.7185 |
| Contract + experience, no abstention | S6 | 9 | 27 | 0.2035 | 0.1951 | 0.2257 | 0.1705 | 0.1086 | 0.0000 | 0.0000 | 1.0000 |
| Contract + experience, no abstention | S2 | 34 | 102 | 0.2660 | 0.2259 | 0.3869 | 0.3058 | 0.1901 | 0.0000 | 0.0000 | 1.0000 |
| Contract + experience, no abstention | S3 | 9 | 27 | 0.4269 | 0.3872 | 0.5546 | 0.4957 | 0.3822 | 0.0000 | 0.0000 | 1.0000 |
| Complete v1 policy | S6 | 9 | 27 | 0.1714 | 0.1684 | 0.1757 | 0.1349 | 0.0894 | 0.8400 | 0.0000 | 1.0000 |
| Complete v1 policy | S2 | 34 | 102 | 0.2372 | 0.2031 | 0.3411 | 0.2715 | 0.1681 | 0.7077 | 0.0000 | 1.0000 |
| Complete v1 policy | S3 | 9 | 27 | 0.3026 | 0.2849 | 0.3546 | 0.3388 | 0.2815 | 0.5000 | 0.0000 | 1.0000 |

## Table S7. Complete retrospective 9 x 9 pool-paired bootstrap F1 contrast matrix (52 pools)

Every entry reports `Row policy F1 minus Column policy F1` with 2,000-resample pool-paired percentile 95% bootstrap confidence intervals (seed 42; `results/retrospective_pairwise_matrix.csv`). In particular, `Contract-only policy minus Static workflow` equals +0.0182 (95% CI: 0.0000 to +0.0438; lower bound touches zero across 52 pools, with S2 difference +0.0278 [0.0000, +0.0637] and S3/S6 differences 0.0000; full metric breakdown in `results/contract_vs_static_ci.json`).

| Row \ Col | Fixed | Fail-srch | Gen-srch | Prompt | Static | Contract | Mem-noC | No-abst | Comp-v1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fixed | 0.0000 | +0.0123 [-0.0084, +0.0329] | -0.0061 [-0.0307, +0.0209] | -0.0784 [-0.1208, -0.0371] | -0.0814 [-0.1236, -0.0405] | -0.0995 [-0.1562, -0.0510] | +0.0354 [-0.0006, +0.0777] | -0.1398 [-0.2086, -0.0695] | -0.0940 [-0.1583, -0.0294] |
| Fail-srch | -0.0123 [-0.0329, +0.0084] | 0.0000 | -0.0185 [-0.0474, +0.0098] | -0.0908 [-0.1349, -0.0487] | -0.0937 [-0.1387, -0.0511] | -0.1119 [-0.1688, -0.0607] | +0.0230 [-0.0072, +0.0573] | -0.1522 [-0.2127, -0.0896] | -0.1063 [-0.1623, -0.0490] |
| Gen-srch | +0.0061 [-0.0209, +0.0307] | +0.0185 [-0.0098, +0.0474] | 0.0000 | -0.0723 [-0.1135, -0.0328] | -0.0753 [-0.1160, -0.0367] | -0.0934 [-0.1505, -0.0434] | +0.0415 [-0.0019, +0.0920] | -0.1337 [-0.2012, -0.0647] | -0.0878 [-0.1518, -0.0237] |
| Prompt | +0.0784 [+0.0371, +0.1208] | +0.0908 [+0.0487, +0.1349] | +0.0723 [+0.0328, +0.1135] | 0.0000 | -0.0029 [-0.0067, +0.0000] | -0.0211 [-0.0474, -0.0027] | +0.1138 [+0.0570, +0.1731] | -0.0614 [-0.1214, -0.0007] | -0.0155 [-0.0695, +0.0399] |
| Static | +0.0814 [+0.0405, +0.1236] | +0.0937 [+0.0511, +0.1387] | +0.0753 [+0.0367, +0.1160] | +0.0029 [+0.0000, +0.0067] | 0.0000 | -0.0182 [-0.0438, +0.0000] | +0.1167 [+0.0595, +0.1761] | -0.0584 [-0.1184, +0.0016] | -0.0126 [-0.0670, +0.0420] |
| Contract | +0.0995 [+0.0510, +0.1562] | +0.1119 [+0.0607, +0.1688] | +0.0934 [+0.0434, +0.1505] | +0.0211 [+0.0027, +0.0474] | +0.0182 [+0.0000, +0.0438] | 0.0000 | +0.1349 [+0.0706, +0.2012] | -0.0403 [-0.0984, +0.0173] | +0.0056 [-0.0491, +0.0588] |
| Mem-noC | -0.0354 [-0.0777, +0.0006] | -0.0230 [-0.0573, +0.0072] | -0.0415 [-0.0920, +0.0019] | -0.1138 [-0.1731, -0.0570] | -0.1167 [-0.1761, -0.0595] | -0.1349 [-0.2012, -0.0706] | 0.0000 | -0.1752 [-0.2306, -0.1226] | -0.1293 [-0.1796, -0.0841] |
| No-abst | +0.1398 [+0.0695, +0.2086] | +0.1522 [+0.0896, +0.2127] | +0.1337 [+0.0647, +0.2012] | +0.0614 [+0.0007, +0.1214] | +0.0584 [-0.0016, +0.1184] | +0.0403 [-0.0173, +0.0984] | +0.1752 [+0.1226, +0.2306] | 0.0000 | +0.0459 [+0.0254, +0.0704] |
| Comp-v1 | +0.0940 [+0.0294, +0.1583] | +0.1063 [+0.0490, +0.1623] | +0.0878 [+0.0237, +0.1518] | +0.0155 [-0.0399, +0.0695] | +0.0126 [-0.0420, +0.0670] | -0.0056 [-0.0588, +0.0491] | +0.1293 [+0.0841, +0.1796] | -0.0459 [-0.0704, -0.0254] | 0.0000 |

### Table S7b. Contract-only policy minus Static workflow across all retrospective metrics (52 pools)

| Metric | Contract-only | Static workflow | Paired Difference | 95% CI Lower | 95% CI Upper | Eligible Pools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| F1 | 0.2427 | 0.2246 | +0.0182 | +0.0000 | +0.0438 | 52 |
| Precision | 0.2490 | 0.2311 | +0.0179 | +0.0000 | +0.0436 | 52 |
| Recall | 0.2554 | 0.2370 | +0.0184 | +0.0000 | +0.0449 | 52 |
| NDCG | 0.2574 | 0.2410 | +0.0164 | -0.0005 | +0.0420 | 52 |
| Hard-constraint rate | 0.2513 | 0.2340 | +0.0173 | -0.0096 | +0.0462 | 52 |
| Slot hit | 0.1645 | 0.1504 | +0.0141 | +0.0000 | +0.0333 | 52 |
| Empty-pool rejection | 0.9250 | 0.8750 | +0.0500 | +0.0000 | +0.1250 | 20 |
| Execution failure rate | 0.0000 | 0.0128 | -0.0128 | -0.0321 | +0.0000 | 52 |
| Evidence consistency | 1.0000 | 0.9872 | +0.0128 | +0.0000 | +0.0321 | 52 |

## Table S8. Matched cross-service controlled replay breakdown (30 tasks per service)

Summarized from `data/mp_confirmation/stage5_cross_llm_execution_tax.csv`. Ten tasks from each scenario (S2, S3, S6) were replayed under identical Stage 2 prompts, strict JSON Schema, temperature 0, and `max_tokens = 400`. Service identifiers are retained verbatim as archived metadata.

| Service Identifier | Arm | Scenario | Tasks | Failed Count | Failure Rate | Evidence Consistency | Wrong-Route Count | Format-Error Count | Tool-Error Sum | Mean F1 (Ref-Positive) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen4-35B-A3B` | fixed | all | 30 | 6 | 0.2000 | 0.6333 | 21 | 5 | 23 | 0.1255 (n=27) |
| `Qwen4-35B-A3B` | fixed | S2 | 10 | 2 | 0.2000 | 0.6000 | 1 | 2 | 1 | 0.1222 (n=10) |
| `Qwen4-35B-A3B` | fixed | S3 | 10 | 1 | 0.1000 | 0.6000 | 10 | 1 | 10 | 0.1852 (n=9) |
| `Qwen4-35B-A3B` | fixed | S6 | 10 | 3 | 0.3000 | 0.7000 | 10 | 2 | 12 | 0.0625 (n=8) |
| `Qwen4-35B-A3B` | contract | all | 30 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.2947 (n=27) |
| `Qwen4-35B-A3B` | contract | S2 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.3289 (n=10) |
| `Qwen4-35B-A3B` | contract | S3 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.4630 (n=9) |
| `Qwen4-35B-A3B` | contract | S6 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.0625 (n=8) |
| `gpt-6.1-sol` | fixed | all | 30 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.2947 (n=27) |
| `gpt-6.1-sol` | fixed | S2 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.3289 (n=10) |
| `gpt-6.1-sol` | fixed | S3 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.4630 (n=9) |
| `gpt-6.1-sol` | fixed | S6 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.0625 (n=8) |
| `gpt-6.1-sol` | contract | all | 30 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.2947 (n=27) |
| `gpt-6.1-sol` | contract | S2 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.3289 (n=10) |
| `gpt-6.1-sol` | contract | S3 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.4630 (n=9) |
| `gpt-6.1-sol` | contract | S6 | 10 | 0 | 0.0000 | 1.0000 | 0 | 0 | 0 | 0.0625 (n=8) |

## Table S9. JARVIS transfer memory-size scaling (N = 230, 460, 920 across 5 seeds)

Rank-only experience heuristic (`tau = 0.0`) evaluated over 36,200 JARVIS compositions (3,247 pools: 2,556 narrow, 691 wide; `data/retrospective_results/stage4_jarvis_external_scaling.csv`). Values report the five-seed mean and min–max range across shared evaluation pools.

| Scenario | Budget K | Memory Size N | Mean Hit-Pool Rate | Seed Range (Min–Max) | Mean Slot-Hit Rate |
| --- | ---: | ---: | ---: | --- | ---: |
| all | 1 | 230 | 0.1624 | 0.1555–0.1746 | 0.1624 |
| all | 1 | 460 | 0.1649 | 0.1447–0.1752 | 0.1649 |
| all | 1 | 920 | 0.1727 | 0.1491–0.1866 | 0.1727 |
| all | 3 | 230 | 0.2944 | 0.2772–0.3046 | 0.1212 |
| all | 3 | 460 | 0.2998 | 0.2713–0.3175 | 0.1241 |
| all | 3 | 920 | 0.3038 | 0.2753–0.3228 | 0.1254 |
| narrow | 1 | 230 | 0.0793 | 0.0708–0.0939 | 0.0793 |
| narrow | 1 | 460 | 0.0837 | 0.0595–0.0966 | 0.0837 |
| narrow | 1 | 920 | 0.0955 | 0.0673–0.1135 | 0.0955 |
| narrow | 3 | 230 | 0.1999 | 0.1776–0.2124 | 0.0720 |
| narrow | 3 | 460 | 0.2031 | 0.1671–0.2261 | 0.0731 |
| narrow | 3 | 920 | 0.2100 | 0.1749–0.2347 | 0.0758 |
| wide | 1 | 230 | 0.4695 | 0.4602–0.4747 | 0.4695 |
| wide | 1 | 460 | 0.4651 | 0.4544–0.4747 | 0.4651 |
| wide | 1 | 920 | 0.4582 | 0.4515–0.4660 | 0.4582 |
| wide | 3 | 230 | 0.6440 | 0.6368–0.6469 | 0.3034 |
| wide | 3 | 460 | 0.6576 | 0.6556–0.6599 | 0.3125 |
| wide | 3 | 920 | 0.6509 | 0.6469–0.6614 | 0.3089 |

## Table S10. JARVIS abstention threshold sweep (tau = 0.0 to 0.5, all scenes, 3,247 pools)

Five-seed mean hit-pool rate, coverage, returned precision, and empty-pool false-positive rate as a function of abstention threshold `tau` (`data/retrospective_results/stage4_jarvis_external_scaling.csv`).

| Budget K | Threshold tau | Mean Hit-Pool Rate | Mean Coverage | Mean Returned Precision | Mean Empty-Pool FPR |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0.0 | 0.1727 | 1.0000 | 0.1727 | 1.0000 |
| 1 | 0.1 | 0.1727 | 0.9983 | 0.1729 | 0.9980 |
| 1 | 0.2 | 0.1708 | 0.9704 | 0.1762 | 0.9589 |
| 1 | 0.3 | 0.1467 | 0.6783 | 0.2369 | 0.6103 |
| 1 | 0.4 | 0.1061 | 0.3845 | 0.3910 | 0.3102 |
| 1 | 0.5 | 0.0848 | 0.2009 | 0.5235 | 0.1177 |
| 3 | 0.0 | 0.3038 | 1.0000 | 0.1254 | 1.0000 |
| 3 | 0.1 | 0.3035 | 0.9983 | 0.1255 | 0.9980 |
| 3 | 0.2 | 0.3002 | 0.9704 | 0.1280 | 0.9589 |
| 3 | 0.3 | 0.2440 | 0.6783 | 0.1656 | 0.6103 |
| 3 | 0.4 | 0.1635 | 0.3845 | 0.2654 | 0.3102 |
| 3 | 0.5 | 0.1175 | 0.2009 | 0.3479 | 0.1177 |

## Table S11. JARVIS per-seed exact two-sided McNemar tests (rank-only heuristic vs raw hard ranking, all scenes)

Exact McNemar tests condition on discordant pools within each seed (`data/retrospective_results/stage4_jarvis_external_scaling.csv`). Seeds share the 3,247 evaluation pools and are reported individually rather than pooled as independent samples. P-values are unadjusted.

| Budget K | Seed | Wins vs Raw | Losses vs Raw | Net Pools | Paired Hit-Rate Delta (95% CI) | Exact McNemar p-value |
| ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 1 | 42 | 77 | 112 | -35 | -0.0108 [-0.0191, -0.0025] | 1.318e-02 |
| 1 | 43 | 162 | 123 | 39 | +0.0120 [+0.0018, +0.0222] | 2.422e-02 |
| 1 | 44 | 137 | 107 | 30 | +0.0092 [+0.0000, +0.0191] | 6.316e-02 |
| 1 | 45 | 72 | 155 | -83 | -0.0256 [-0.0348, -0.0163] | 3.742e-08 |
| 1 | 46 | 144 | 127 | 17 | +0.0052 [-0.0046, +0.0154] | 3.311e-01 |
| 3 | 42 | 178 | 72 | 106 | +0.0326 [+0.0228, +0.0422] | 1.553e-11 |
| 3 | 43 | 274 | 76 | 198 | +0.0610 [+0.0502, +0.0721] | 2.145e-27 |
| 3 | 44 | 250 | 68 | 182 | +0.0561 [+0.0456, +0.0665] | 1.325e-25 |
| 3 | 45 | 150 | 106 | 44 | +0.0136 [+0.0031, +0.0231] | 7.081e-03 |
| 3 | 46 | 236 | 83 | 153 | +0.0471 [+0.0363, +0.0576] | 3.824e-18 |

## Table S12. Complete 33-row chemical-family hard-cutoff failure and recovery attribution

Post-evaluation descriptive attribution across both the retrospective (`final_test`) and archive-unseen MP confirmation (`blind_mp_test`) cohorts (`data/mp_confirmation/stage5_chemistry_families.csv`). Grouping rules are element-presence indicators defined directly on each reduced composition: `oxide_or_oxygen_containing` (contains O), `chalcogenide_nonoxygen` (contains S, Se, or Te; archived label does not exclude co-occurring O), `halide` (contains F, Cl, Br, or I), `nitride_or_phosphide` (contains N or P), `transition_metal_containing` (contains a d-block transition metal), `no_transition_metal` (complement), and `other_anion_or_intermetallic` (lacks O, S, Se, Te, F, Cl, Br, I, N, P). Categories are nonexclusive, and denominators represent candidate–task pairs rather than unique compounds.

| Cohort | Scene | Chemical Family | Candidate–Task Pairs | True Feasible | Hard False Negatives | Hard FNR | Expected Recovered (5 Policies) | Recovery Rate |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `final_test` | S6 | `oxide_or_oxygen_containing` | 681 | 113 | 110 | 0.9735 | 15.20 | 0.1382 |
| `final_test` | S6 | `no_transition_metal` | 435 | 73 | 72 | 0.9863 | 10.80 | 0.1500 |
| `final_test` | S6 | `halide` | 96 | 18 | 18 | 1.0000 | 1.00 | 0.0556 |
| `final_test` | S6 | `transition_metal_containing` | 246 | 40 | 38 | 0.9500 | 4.40 | 0.1158 |
| `final_test` | S6 | `nitride_or_phosphide` | 120 | 15 | 15 | 1.0000 | 1.20 | 0.0800 |
| `final_test` | S6 | `chalcogenide_nonoxygen` | 96 | 18 | 17 | 0.9444 | 6.60 | 0.3882 |
| `final_test` | S2 | `oxide_or_oxygen_containing` | 1005 | 120 | 64 | 0.5333 | 1.20 | 0.0188 |
| `final_test` | S2 | `nitride_or_phosphide` | 378 | 47 | 26 | 0.5532 | 0.20 | 0.0077 |
| `final_test` | S2 | `transition_metal_containing` | 1923 | 167 | 93 | 0.5569 | 2.40 | 0.0258 |
| `final_test` | S2 | `no_transition_metal` | 579 | 58 | 23 | 0.3966 | 1.00 | 0.0435 |
| `final_test` | S2 | `other_anion_or_intermetallic` | 954 | 16 | 3 | 0.1875 | 0.40 | 0.1333 |
| `final_test` | S2 | `chalcogenide_nonoxygen` | 321 | 62 | 34 | 0.5484 | 2.40 | 0.0706 |
| `final_test` | S2 | `halide` | 318 | 55 | 34 | 0.6182 | 0.00 | 0.0000 |
| `final_test` | S3 | `oxide_or_oxygen_containing` | 84 | 2 | 2 | 1.0000 | 0.00 | 0.0000 |
| `final_test` | S3 | `chalcogenide_nonoxygen` | 279 | 62 | 9 | 0.1452 | 2.80 | 0.3111 |
| `final_test` | S3 | `no_transition_metal` | 360 | 45 | 15 | 0.3333 | 2.40 | 0.1600 |
| `final_test` | S3 | `transition_metal_containing` | 318 | 57 | 14 | 0.2456 | 4.20 | 0.3000 |
| `final_test` | S3 | `other_anion_or_intermetallic` | 39 | 11 | 6 | 0.5455 | 2.20 | 0.3667 |
| `final_test` | S3 | `halide` | 288 | 23 | 6 | 0.2609 | 1.00 | 0.1667 |
| `final_test` | S3 | `nitride_or_phosphide` | 147 | 20 | 9 | 0.4500 | 0.60 | 0.0667 |
| `blind_mp_test` | S2 | `oxide_or_oxygen_containing` | 993 | 62 | 37 | 0.5968 | 0.40 | 0.0108 |
| `blind_mp_test` | S2 | `nitride_or_phosphide` | 444 | 31 | 14 | 0.4516 | 0.20 | 0.0143 |
| `blind_mp_test` | S2 | `transition_metal_containing` | 1983 | 104 | 63 | 0.6058 | 0.40 | 0.0063 |
| `blind_mp_test` | S2 | `chalcogenide_nonoxygen` | 396 | 56 | 35 | 0.6250 | 0.40 | 0.0114 |
| `blind_mp_test` | S2 | `other_anion_or_intermetallic` | 936 | 21 | 15 | 0.7143 | 0.00 | 0.0000 |
| `blind_mp_test` | S2 | `no_transition_metal` | 537 | 50 | 26 | 0.5200 | 0.40 | 0.0154 |
| `blind_mp_test` | S2 | `halide` | 315 | 27 | 15 | 0.5556 | 0.00 | 0.0000 |
| `blind_mp_test` | S6 | `oxide_or_oxygen_containing` | 2520 | 351 | 253 | 0.7208 | 56.40 | 0.2229 |
| `blind_mp_test` | S6 | `transition_metal_containing` | 1815 | 210 | 159 | 0.7571 | 26.60 | 0.1673 |
| `blind_mp_test` | S6 | `nitride_or_phosphide` | 447 | 74 | 37 | 0.5000 | 14.40 | 0.3892 |
| `blind_mp_test` | S6 | `no_transition_metal` | 705 | 141 | 94 | 0.6667 | 29.80 | 0.3170 |
| `blind_mp_test` | S6 | `chalcogenide_nonoxygen` | 318 | 73 | 52 | 0.7123 | 13.20 | 0.2538 |
| `blind_mp_test` | S6 | `halide` | 303 | 50 | 43 | 0.8600 | 6.80 | 0.1581 |

## Table S13. Archive-unseen MP confirmation risk–coverage decomposition and threshold sweep

Row-level decisions are archived in `results/risk_coverage_rows.csv` (900 task–policy instances per deterministic policy; 5 seeds averaged within task before pool aggregation for stochastic policies). Panel (a) gives overall, S2, and S6 estimates with eligible pool and task-instance counts; Panel (b) gives pool-paired contrasts; Panel (c) reports the empirical abstention threshold sweep (`tau = 0.0` to `0.7`) on the base and stronger v2 risk policies.

### Table S13a. Risk–coverage metrics by policy and scenario (60 pools, 180 tasks)

| Policy | Scene | Metric | Estimate | 95% CI Lower | 95% CI Upper | Eligible Pools | Eligible Instances |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Base hard-cutoff | all | `overall_f1` | 0.1859 | 0.1172 | 0.2593 | 60 | 159 |
| Base hard-cutoff | all | `coverage` | 0.6444 | 0.5833 | 0.7056 | 60 | 180 |
| Base hard-cutoff | all | `false_rejection_rate` | 0.2750 | 0.2056 | 0.3417 | 60 | 159 |
| Base hard-cutoff | all | `empty_pool_rejection` | 0.8000 | 0.6000 | 0.9667 | 15 | 21 |
| Base hard-cutoff | all | `accepted_only_f1` | 0.2545 | 0.1646 | 0.3494 | 60 | 111 |
| Base hard-cutoff | S2 | `overall_f1` | 0.1330 | 0.0407 | 0.2500 | 30 | 70 |
| Base hard-cutoff | S2 | `coverage` | 0.6778 | 0.6000 | 0.7556 | 30 | 90 |
| Base hard-cutoff | S2 | `false_rejection_rate` | 0.1667 | 0.1000 | 0.2389 | 30 | 70 |
| Base hard-cutoff | S2 | `empty_pool_rejection` | 0.7857 | 0.5714 | 0.9643 | 14 | 20 |
| Base hard-cutoff | S2 | `accepted_only_f1` | 0.1533 | 0.0444 | 0.2867 | 30 | 56 |
| Base hard-cutoff | S6 | `overall_f1` | 0.2389 | 0.1537 | 0.3337 | 30 | 89 |
| Base hard-cutoff | S6 | `coverage` | 0.6111 | 0.5222 | 0.7111 | 30 | 90 |
| Base hard-cutoff | S6 | `false_rejection_rate` | 0.3833 | 0.2889 | 0.4778 | 30 | 89 |
| Base hard-cutoff | S6 | `empty_pool_rejection` | 1.0000 | 1.0000 | 1.0000 | 1 | 1 |
| Base hard-cutoff | S6 | `accepted_only_f1` | 0.3557 | 0.2292 | 0.4943 | 30 | 55 |
| Complete v1 policy | all | `overall_f1` | 0.2515 | 0.1914 | 0.3110 | 60 | 159 |
| Complete v1 policy | all | `coverage` | 0.8533 | 0.8044 | 0.9000 | 60 | 180 |
| Complete v1 policy | all | `false_rejection_rate` | 0.0811 | 0.0478 | 0.1172 | 60 | 159 |
| Complete v1 policy | all | `empty_pool_rejection` | 0.6600 | 0.5000 | 0.8133 | 15 | 21 |
| Complete v1 policy | all | `accepted_only_f1` | 0.2623 | 0.2024 | 0.3212 | 60 | 155 |
| Complete v1 policy | S2 | `overall_f1` | 0.1074 | 0.0500 | 0.1730 | 30 | 70 |
| Complete v1 policy | S2 | `coverage` | 0.7067 | 0.6444 | 0.7644 | 30 | 90 |
| Complete v1 policy | S2 | `false_rejection_rate` | 0.1622 | 0.1100 | 0.2178 | 30 | 70 |
| Complete v1 policy | S2 | `empty_pool_rejection` | 0.7071 | 0.5643 | 0.8429 | 14 | 20 |
| Complete v1 policy | S2 | `accepted_only_f1` | 0.1290 | 0.0639 | 0.2003 | 30 | 66 |
| Complete v1 policy | S6 | `overall_f1` | 0.3957 | 0.3265 | 0.4683 | 30 | 89 |
| Complete v1 policy | S6 | `coverage` | 1.0000 | 1.0000 | 1.0000 | 30 | 90 |
| Complete v1 policy | S6 | `false_rejection_rate` | 0.0000 | 0.0000 | 0.0000 | 30 | 89 |
| Complete v1 policy | S6 | `empty_pool_rejection` | 0.0000 | 0.0000 | 0.0000 | 1 | 1 |
| Complete v1 policy | S6 | `accepted_only_f1` | 0.3957 | 0.3265 | 0.4683 | 30 | 89 |
| Quantile-gated v2 policy | all | `overall_f1` | 0.1462 | 0.0998 | 0.2007 | 60 | 159 |
| Quantile-gated v2 policy | all | `coverage` | 0.5089 | 0.4222 | 0.5978 | 60 | 180 |
| Quantile-gated v2 policy | all | `false_rejection_rate` | 0.4350 | 0.3500 | 0.5178 | 60 | 159 |
| Quantile-gated v2 policy | all | `empty_pool_rejection` | 0.9800 | 0.9400 | 1.0000 | 15 | 21 |
| Quantile-gated v2 policy | all | `accepted_only_f1` | 0.2196 | 0.1504 | 0.2892 | 54 | 103 |
| Quantile-gated v2 policy | S2 | `overall_f1` | 0.0318 | 0.0009 | 0.0709 | 30 | 70 |
| Quantile-gated v2 policy | S2 | `coverage` | 0.2800 | 0.2133 | 0.3444 | 30 | 90 |
| Quantile-gated v2 policy | S2 | `false_rejection_rate` | 0.6133 | 0.5133 | 0.7167 | 30 | 70 |
| Quantile-gated v2 policy | S2 | `empty_pool_rejection` | 0.9786 | 0.9357 | 1.0000 | 14 | 20 |
| Quantile-gated v2 policy | S2 | `accepted_only_f1` | 0.0979 | 0.0083 | 0.2125 | 24 | 31 |
| Quantile-gated v2 policy | S6 | `overall_f1` | 0.2605 | 0.1886 | 0.3349 | 30 | 89 |
| Quantile-gated v2 policy | S6 | `coverage` | 0.7378 | 0.6289 | 0.8422 | 30 | 90 |
| Quantile-gated v2 policy | S6 | `false_rejection_rate` | 0.2567 | 0.1544 | 0.3633 | 30 | 89 |
| Quantile-gated v2 policy | S6 | `empty_pool_rejection` | 1.0000 | 1.0000 | 1.0000 | 1 | 1 |
| Quantile-gated v2 policy | S6 | `accepted_only_f1` | 0.3169 | 0.2394 | 0.3967 | 30 | 72 |
| Stronger-predictor hard-cutoff | all | `overall_f1` | 0.2948 | 0.2122 | 0.3804 | 60 | 159 |
| Stronger-predictor hard-cutoff | all | `coverage` | 0.7889 | 0.7222 | 0.8556 | 60 | 180 |
| Stronger-predictor hard-cutoff | all | `false_rejection_rate` | 0.1500 | 0.0916 | 0.2139 | 60 | 159 |
| Stronger-predictor hard-cutoff | all | `empty_pool_rejection` | 0.5333 | 0.3000 | 0.7667 | 15 | 21 |
| Stronger-predictor hard-cutoff | all | `accepted_only_f1` | 0.3348 | 0.2471 | 0.4262 | 59 | 133 |
| Stronger-predictor hard-cutoff | S2 | `overall_f1` | 0.1209 | 0.0431 | 0.2191 | 30 | 70 |
| Stronger-predictor hard-cutoff | S2 | `coverage` | 0.7333 | 0.6333 | 0.8222 | 30 | 90 |
| Stronger-predictor hard-cutoff | S2 | `false_rejection_rate` | 0.1444 | 0.0722 | 0.2167 | 30 | 70 |
| Stronger-predictor hard-cutoff | S2 | `empty_pool_rejection` | 0.5714 | 0.3214 | 0.7857 | 14 | 20 |
| Stronger-predictor hard-cutoff | S2 | `accepted_only_f1` | 0.1302 | 0.0500 | 0.2308 | 30 | 58 |
| Stronger-predictor hard-cutoff | S6 | `overall_f1` | 0.4687 | 0.3605 | 0.5737 | 30 | 89 |
| Stronger-predictor hard-cutoff | S6 | `coverage` | 0.8444 | 0.7333 | 0.9333 | 30 | 90 |
| Stronger-predictor hard-cutoff | S6 | `false_rejection_rate` | 0.1556 | 0.0667 | 0.2667 | 30 | 89 |
| Stronger-predictor hard-cutoff | S6 | `empty_pool_rejection` | 0.0000 | 0.0000 | 0.0000 | 1 | 1 |
| Stronger-predictor hard-cutoff | S6 | `accepted_only_f1` | 0.5466 | 0.4312 | 0.6626 | 29 | 75 |
| Stronger-predictor risk policy | all | `overall_f1` | 0.1084 | 0.0613 | 0.1571 | 60 | 159 |
| Stronger-predictor risk policy | all | `coverage` | 0.2944 | 0.2167 | 0.3778 | 60 | 180 |
| Stronger-predictor risk policy | all | `false_rejection_rate` | 0.6444 | 0.5500 | 0.7361 | 60 | 159 |
| Stronger-predictor risk policy | all | `empty_pool_rejection` | 1.0000 | 1.0000 | 1.0000 | 15 | 21 |
| Stronger-predictor risk policy | all | `accepted_only_f1` | 0.3206 | 0.1923 | 0.4515 | 36 | 53 |
| Stronger-predictor risk policy | S2 | `overall_f1` | 0.0389 | 0.0000 | 0.0889 | 30 | 70 |
| Stronger-predictor risk policy | S2 | `coverage` | 0.1444 | 0.0889 | 0.2000 | 30 | 90 |
| Stronger-predictor risk policy | S2 | `false_rejection_rate` | 0.7389 | 0.6000 | 0.8611 | 30 | 70 |
| Stronger-predictor risk policy | S2 | `empty_pool_rejection` | 1.0000 | 1.0000 | 1.0000 | 14 | 20 |
| Stronger-predictor risk policy | S2 | `accepted_only_f1` | 0.2308 | 0.0000 | 0.4615 | 13 | 13 |
| Stronger-predictor risk policy | S6 | `overall_f1` | 0.1779 | 0.1032 | 0.2587 | 30 | 89 |
| Stronger-predictor risk policy | S6 | `coverage` | 0.4444 | 0.3222 | 0.5667 | 30 | 90 |
| Stronger-predictor risk policy | S6 | `false_rejection_rate` | 0.5500 | 0.4276 | 0.6722 | 30 | 89 |
| Stronger-predictor risk policy | S6 | `empty_pool_rejection` | 1.0000 | 1.0000 | 1.0000 | 1 | 1 |
| Stronger-predictor risk policy | S6 | `accepted_only_f1` | 0.3714 | 0.2228 | 0.5303 | 23 | 40 |

### Table S13b. Pool-paired risk–coverage contrasts (all scenes, 2,000 bootstrap resamples)

| Contrast (Policy A minus Policy B) | Metric | Paired Difference | 95% CI Lower | 95% CI Upper | Eligible Pools |
| --- | --- | ---: | ---: | ---: | ---: |
| Quantile-gated v2 policy − Complete v1 policy | `overall_f1` | -0.1054 | -0.1437 | -0.0663 | 60 |
| Quantile-gated v2 policy − Complete v1 policy | `coverage` | -0.3444 | -0.4022 | -0.2800 | 60 |
| Quantile-gated v2 policy − Complete v1 policy | `false_rejection_rate` | +0.3539 | +0.2828 | +0.4200 | 60 |
| Quantile-gated v2 policy − Complete v1 policy | `empty_pool_rejection` | +0.3200 | +0.1733 | +0.4667 | 15 |
| Quantile-gated v2 policy − Complete v1 policy | `accepted_only_f1` | -0.0601 | -0.1053 | -0.0148 | 54 |
| Quantile-gated v2 policy − Base hard-cutoff | `overall_f1` | -0.0398 | -0.1082 | +0.0248 | 60 |
| Quantile-gated v2 policy − Base hard-cutoff | `coverage` | -0.1356 | -0.2244 | -0.0444 | 60 |
| Quantile-gated v2 policy − Base hard-cutoff | `false_rejection_rate` | +0.1600 | +0.0600 | +0.2639 | 60 |
| Quantile-gated v2 policy − Base hard-cutoff | `empty_pool_rejection` | +0.1800 | +0.0333 | +0.3533 | 15 |
| Quantile-gated v2 policy − Base hard-cutoff | `accepted_only_f1` | -0.0447 | -0.1375 | +0.0348 | 54 |
| Complete v1 policy − Base hard-cutoff | `overall_f1` | +0.0656 | -0.0046 | +0.1336 | 60 |
| Complete v1 policy − Base hard-cutoff | `coverage` | +0.2089 | +0.1389 | +0.2778 | 60 |
| Complete v1 policy − Base hard-cutoff | `false_rejection_rate` | -0.1939 | -0.2656 | -0.1205 | 60 |
| Complete v1 policy − Base hard-cutoff | `empty_pool_rejection` | -0.1400 | -0.3067 | -0.0000 | 15 |
| Complete v1 policy − Base hard-cutoff | `accepted_only_f1` | +0.0078 | -0.0743 | +0.0830 | 60 |
| Stronger-predictor risk policy − Stronger-predictor hard-cutoff | `overall_f1` | -0.1864 | -0.2718 | -0.1018 | 60 |
| Stronger-predictor risk policy − Stronger-predictor hard-cutoff | `coverage` | -0.4944 | -0.5833 | -0.4110 | 60 |
| Stronger-predictor risk policy − Stronger-predictor hard-cutoff | `false_rejection_rate` | +0.4944 | +0.3972 | +0.5917 | 60 |
| Stronger-predictor risk policy − Stronger-predictor hard-cutoff | `empty_pool_rejection` | +0.4667 | +0.2333 | +0.7000 | 15 |
| Stronger-predictor risk policy − Stronger-predictor hard-cutoff | `accepted_only_f1` | -0.0586 | -0.2195 | +0.1016 | 36 |
| Stronger-predictor hard-cutoff − Base hard-cutoff | `overall_f1` | +0.1089 | +0.0267 | +0.1913 | 60 |
| Stronger-predictor hard-cutoff − Base hard-cutoff | `coverage` | +0.1444 | +0.0667 | +0.2222 | 60 |
| Stronger-predictor hard-cutoff − Base hard-cutoff | `false_rejection_rate` | -0.1250 | -0.2000 | -0.0528 | 60 |
| Stronger-predictor hard-cutoff − Base hard-cutoff | `empty_pool_rejection` | -0.2667 | -0.5000 | -0.0333 | 15 |
| Stronger-predictor hard-cutoff − Base hard-cutoff | `accepted_only_f1` | +0.0816 | -0.0089 | +0.1717 | 59 |

### Table S13c. Empirical abstention threshold sweep on MP confirmation (`tau = 0.0` to `0.7`)

| Policy Sweep | Threshold tau | Overall F1 | Coverage | False-Rejection Rate | Empty-Pool Rejection | Accepted-Only F1 | Accepted Pools |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `v2_base_sweep` | 0.00 | 0.2384 | 1.0000 | 0.0000 | 0.0000 | 0.2384 | 60 |
| `v2_base_sweep` | 0.10 | 0.2373 | 0.9578 | 0.0111 | 0.3000 | 0.2382 | 60 |
| `v2_base_sweep` | 0.15 | 0.2336 | 0.9133 | 0.0328 | 0.5000 | 0.2384 | 60 |
| `v2_base_sweep` | 0.20 | 0.2217 | 0.8489 | 0.0900 | 0.6267 | 0.2372 | 60 |
| `v2_base_sweep` | 0.25 | 0.2123 | 0.7722 | 0.1433 | 0.8267 | 0.2414 | 60 |
| `v2_base_sweep` | 0.30 | 0.2069 | 0.7400 | 0.1728 | 0.8800 | 0.2399 | 60 |
| `v2_base_sweep` | 0.35 | 0.2016 | 0.6978 | 0.2078 | 0.9667 | 0.2354 | 60 |
| `v2_base_sweep` | 0.40 | 0.1763 | 0.6300 | 0.2806 | 0.9667 | 0.2221 | 60 |
| `v2_base_sweep` | 0.45 | 0.1490 | 0.5533 | 0.3683 | 0.9667 | 0.2306 | 60 |
| `v2_base_sweep` | 0.50 | 0.0946 | 0.3422 | 0.6167 | 1.0000 | 0.2376 | 49 |
| `v2_base_sweep` | 0.60 | 0.0172 | 0.1011 | 0.8728 | 1.0000 | 0.1384 | 28 |
| `v2_base_sweep` | 0.70 | 0.0044 | 0.0267 | 0.9633 | 1.0000 | 0.2308 | 13 |
| `v2_strong_sweep` | 0.00 | 0.2943 | 1.0000 | 0.0000 | 0.0000 | 0.2943 | 60 |
| `v2_strong_sweep` | 0.10 | 0.2943 | 0.9833 | 0.0056 | 0.1333 | 0.2952 | 60 |
| `v2_strong_sweep` | 0.15 | 0.2906 | 0.9556 | 0.0222 | 0.2333 | 0.2929 | 60 |
| `v2_strong_sweep` | 0.20 | 0.2813 | 0.8722 | 0.0667 | 0.5667 | 0.2965 | 60 |
| `v2_strong_sweep` | 0.25 | 0.2671 | 0.8278 | 0.0972 | 0.7333 | 0.2889 | 60 |
| `v2_strong_sweep` | 0.30 | 0.2616 | 0.7944 | 0.1250 | 0.7667 | 0.2868 | 60 |
| `v2_strong_sweep` | 0.35 | 0.2556 | 0.7556 | 0.1667 | 0.8000 | 0.2909 | 60 |
| `v2_strong_sweep` | 0.40 | 0.2160 | 0.6278 | 0.2833 | 0.9333 | 0.2682 | 60 |
| `v2_strong_sweep` | 0.45 | 0.1705 | 0.5333 | 0.3778 | 0.9333 | 0.2488 | 58 |
| `v2_strong_sweep` | 0.50 | 0.1173 | 0.3778 | 0.5333 | 1.0000 | 0.2532 | 50 |
| `v2_strong_sweep` | 0.60 | 0.0393 | 0.1500 | 0.7889 | 1.0000 | 0.2112 | 23 |
| `v2_strong_sweep` | 0.70 | 0.0056 | 0.0056 | 0.9944 | 1.0000 | 1.0000 | 1 |

## Table S14. Matched standard kNN and Nadaraya–Watson kernel-regression baselines

Both conventional local estimators use identical composition exclusions, prediction-space distance coordinates, candidate pools, budgets, and tie-breaking (`results/baseline_knn.csv`, `results/baseline_kernel.csv`, `results/baseline_local_summary.json`). Hyperparameters were selected strictly on the `select` split: `k = 31` (920-composition bank) and `k = 75` (2,584-composition bank) for uniform-weight kNN; `bandwidth = 3.0` for Nadaraya–Watson kernel regression on both banks.

### Table S14a. `select`-split hyperparameter grid search

| Memory Bank | Estimator | Hyperparameter | Select-Split F1 |
| --- | --- | ---: | ---: |
| 920-comp (v1-matched) | knn | 5 | 0.2378 |
| 920-comp (v1-matched) | knn | 11 | 0.2247 |
| 920-comp (v1-matched) | knn | 21 | 0.2583 |
| 920-comp (v1-matched) | knn | 31 | 0.3008 |
| 920-comp (v1-matched) | knn | 51 | 0.2045 |
| 920-comp (v1-matched) | knn | 75 | 0.2348 |
| 920-comp (v1-matched) | kernel | 0.25 | 0.2322 |
| 920-comp (v1-matched) | kernel | 0.5 | 0.1877 |
| 920-comp (v1-matched) | kernel | 1.0 | 0.2617 |
| 920-comp (v1-matched) | kernel | 1.5 | 0.2496 |
| 920-comp (v1-matched) | kernel | 2.0 | 0.2900 |
| 920-comp (v1-matched) | kernel | 3.0 | 0.3001 |
| 2,584-comp (v2-matched) | knn | 5 | 0.1818 |
| 2,584-comp (v2-matched) | knn | 11 | 0.1675 |
| 2,584-comp (v2-matched) | knn | 21 | 0.2057 |
| 2,584-comp (v2-matched) | knn | 31 | 0.2576 |
| 2,584-comp (v2-matched) | knn | 51 | 0.3114 |
| 2,584-comp (v2-matched) | knn | 75 | 0.3282 |
| 2,584-comp (v2-matched) | kernel | 0.25 | 0.1629 |
| 2,584-comp (v2-matched) | kernel | 0.5 | 0.2155 |
| 2,584-comp (v2-matched) | kernel | 1.0 | 0.2718 |
| 2,584-comp (v2-matched) | kernel | 1.5 | 0.2988 |
| 2,584-comp (v2-matched) | kernel | 2.0 | 0.3271 |
| 2,584-comp (v2-matched) | kernel | 3.0 | 0.3316 |

### Table S14b. Archive-unseen MP confirmation results (60 pools, rank-only coverage = 1.0000)

| Memory Bank | Estimator & Ranking Mode | Selected Param | Overall F1 | Precision | Recall | NDCG | Slot Hit | Diff vs Complete v1 (95% CI) | Diff vs Base Hard-Cutoff (95% CI) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 920-comp | `knn_prob_then_util` | 31 | 0.2614 | 0.2215 | 0.3907 | 0.3400 | 0.2159 | +0.0099 [-0.0280, +0.0470] | +0.0755 [-0.0093, +0.1546] |
| 920-comp | `knn_prob_times_util` | 31 | 0.2517 | 0.2131 | 0.3769 | 0.3307 | 0.2085 | +0.0002 [-0.0296, +0.0297] | +0.0658 [-0.0160, +0.1378] |
| 920-comp | `kernel_prob_then_util` | 3.0 | 0.2765 | 0.2404 | 0.3917 | 0.3467 | 0.2163 | +0.0250 [-0.0272, +0.0870] | +0.0906 [+0.0201, +0.1582] |
| 920-comp | `kernel_prob_times_util` | 3.0 | 0.2790 | 0.2450 | 0.3880 | 0.3506 | 0.2181 | +0.0275 [-0.0270, +0.0867] | +0.0931 [+0.0422, +0.1419] |
| 2,584-comp | `knn_prob_then_util` | 75 | 0.2466 | 0.2094 | 0.3694 | 0.3247 | 0.2048 | -0.0049 [-0.0420, +0.0297] | +0.0607 [-0.0153, +0.1245] |
| 2,584-comp | `knn_prob_times_util` | 75 | 0.2602 | 0.2219 | 0.3866 | 0.3347 | 0.2144 | +0.0087 [-0.0210, +0.0417] | +0.0743 [+0.0022, +0.1360] |
| 2,584-comp | `kernel_prob_then_util` | 3.0 | 0.2403 | 0.2043 | 0.3519 | 0.3073 | 0.2015 | -0.0112 [-0.0522, +0.0313] | +0.0544 [-0.0252, +0.1283] |
| 2,584-comp | `kernel_prob_times_util` | 3.0 | 0.2739 | 0.2393 | 0.3824 | 0.3436 | 0.2152 | +0.0223 [-0.0307, +0.0801] | +0.0879 [+0.0351, +0.1412] |

### Table S14c. JARVIS external transfer results (36,200 compositions, 3,247 pools)

| Memory Bank | Estimator & Mode | Budget K | Hit-Pool Rate | Diff vs Raw Hard Ranking (95% CI) | Diff vs Experience Heuristic (95% CI) | Exact McNemar p vs Raw |
| --- | --- | ---: | ---: | --- | --- | ---: |
| 920-comp | `knn_prob_then_util` | 1 | 0.2039 | +0.0293 [+0.0172, +0.0413] | +0.0312 [+0.0227, +0.0399] | 9.302e-07 |
| 920-comp | `knn_prob_then_util` | 3 | 0.3311 | +0.0693 [+0.0570, +0.0816] | +0.0272 [+0.0188, +0.0361] | 5.411e-27 |
| 920-comp | `knn_prob_times_util` | 1 | 0.2048 | +0.0302 [+0.0188, +0.0419] | +0.0322 [+0.0238, +0.0409] | 2.132e-07 |
| 920-comp | `knn_prob_times_util` | 3 | 0.3326 | +0.0708 [+0.0588, +0.0832] | +0.0288 [+0.0204, +0.0375] | 8.636e-29 |
| 920-comp | `kernel_prob_then_util` | 1 | 0.1078 | -0.0668 [-0.0785, -0.0554] | -0.0649 [-0.0739, -0.0553] | 1.628e-32 |
| 920-comp | `kernel_prob_then_util` | 3 | 0.1722 | -0.0896 [-0.1032, -0.0758] | -0.1317 [-0.1448, -0.1187] | 4.601e-39 |
| 920-comp | `kernel_prob_times_util` | 1 | 0.1836 | +0.0089 [+0.0006, +0.0169] | +0.0109 [+0.0033, +0.0191] | 3.712e-02 |
| 920-comp | `kernel_prob_times_util` | 3 | 0.3089 | +0.0471 [+0.0376, +0.0567] | +0.0051 [-0.0022, +0.0128] | 4.437e-24 |
| 2,584-comp | `knn_prob_then_util` | 1 | 0.2227 | +0.0480 [+0.0366, +0.0597] | +0.0500 [+0.0409, +0.0599] | 5.393e-17 |
| 2,584-comp | `knn_prob_then_util` | 3 | 0.3511 | +0.0893 [+0.0776, +0.1016] | +0.0472 [+0.0383, +0.0567] | 1.415e-47 |
| 2,584-comp | `knn_prob_times_util` | 1 | 0.2242 | +0.0496 [+0.0388, +0.0607] | +0.0516 [+0.0424, +0.0613] | 1.574e-19 |
| 2,584-comp | `knn_prob_times_util` | 3 | 0.3517 | +0.0899 [+0.0782, +0.1022] | +0.0479 [+0.0388, +0.0570] | 2.390e-49 |
| 2,584-comp | `kernel_prob_then_util` | 1 | 0.1096 | -0.0650 [-0.0764, -0.0539] | -0.0630 [-0.0715, -0.0541] | 1.663e-32 |
| 2,584-comp | `kernel_prob_then_util` | 3 | 0.1943 | -0.0674 [-0.0788, -0.0570] | -0.1095 [-0.1207, -0.0982] | 4.189e-36 |
| 2,584-comp | `kernel_prob_times_util` | 1 | 0.1789 | +0.0043 [-0.0037, +0.0120] | +0.0063 [-0.0014, +0.0140] | 3.159e-01 |
| 2,584-comp | `kernel_prob_times_util` | 3 | 0.3034 | +0.0416 [+0.0326, +0.0505] | -0.0005 [-0.0078, +0.0069] | 2.579e-20 |

## Table S15. Split-conformal 90% interval calibration and decile residual diagnostics on MP confirmation

Absolute residuals on the 1,664-composition calibration set define split-conformal 90% prediction radii evaluated on the 1,680 archive-unseen MP confirmation compositions (`results/strong_predictor_calibration.json`). Both predictors achieve well-calibrated marginal coverage (> 0.90), showing no aggregate interval under-coverage for either target; the stronger risk policy's 64.44% false-rejection rate is consistent with conservative pool-level max-statistic gating, although marginal coverage does not rule out subgroup conditional miscalibration.

### Table S15a. Marginal calibration summary (n = 1,680 confirmation compositions)

| Predictor | Target | Cal 90% Radius | MAE | RMSE | Mean Signed Bias | Empirical 90% Coverage | Median Width | Threshold-Crossing Rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base predictor | Band gap (eV) | 1.9375 | 0.8077 | 1.1097 | +0.1392 | 0.9107 | 2.9822 | 0.4923 |
| Base predictor | Hull energy (eV/atom) | 0.2356 | 0.1018 | 0.1917 | -0.0109 | 0.9024 | 0.3049 | 0.9095 |
| Stronger 30k predictor | Band gap (eV) | 1.7467 | 0.6040 | 0.9248 | +0.0386 | 0.9280 | 2.4874 | 0.3417 |
| Stronger 30k predictor | Hull energy (eV/atom) | 0.2101 | 0.0720 | 0.1401 | -0.0002 | 0.9202 | 0.2637 | 0.8631 |

### Table S15b. Prediction-decile reliability bins (Stronger 30k predictor, n = 168 per decile)

| Target | Decile | Mean Predicted | Mean Reference | Mean Signed Error | Bin MAE | Bin 90% Coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Band gap (eV) | 1 | 0.0000 | 0.0147 | -0.0147 | 0.0147 | 1.0000 |
| Band gap (eV) | 2 | 0.0068 | 0.0155 | -0.0087 | 0.0210 | 1.0000 |
| Band gap (eV) | 3 | 0.0814 | 0.0569 | +0.0245 | 0.1151 | 1.0000 |
| Band gap (eV) | 4 | 0.2922 | 0.2083 | +0.0838 | 0.3218 | 1.0000 |
| Band gap (eV) | 5 | 0.5692 | 0.3913 | +0.1779 | 0.5154 | 0.9881 |
| Band gap (eV) | 6 | 0.9199 | 0.8163 | +0.1036 | 0.7896 | 0.9643 |
| Band gap (eV) | 7 | 1.2808 | 1.1369 | +0.1439 | 0.9425 | 0.9524 |
| Band gap (eV) | 8 | 1.7651 | 1.7197 | +0.0455 | 1.0881 | 0.8095 |
| Band gap (eV) | 9 | 2.4049 | 2.6062 | -0.2014 | 1.0984 | 0.7560 |
| Band gap (eV) | 10 | 3.8931 | 3.8616 | +0.0315 | 1.1334 | 0.8095 |
| Hull energy (eV/atom) | 1 | 0.0000 | 0.0024 | -0.0024 | 0.0024 | 1.0000 |
| Hull energy (eV/atom) | 2 | 0.0021 | 0.0062 | -0.0041 | 0.0077 | 1.0000 |
| Hull energy (eV/atom) | 3 | 0.0134 | 0.0177 | -0.0043 | 0.0221 | 0.9940 |
| Hull energy (eV/atom) | 4 | 0.0282 | 0.0246 | +0.0036 | 0.0336 | 0.9881 |
| Hull energy (eV/atom) | 5 | 0.0447 | 0.0467 | -0.0020 | 0.0519 | 0.9702 |
| Hull energy (eV/atom) | 6 | 0.0677 | 0.0528 | +0.0149 | 0.0523 | 0.9881 |
| Hull energy (eV/atom) | 7 | 0.0994 | 0.0980 | +0.0015 | 0.0713 | 0.9702 |
| Hull energy (eV/atom) | 8 | 0.1501 | 0.1504 | -0.0003 | 0.0978 | 0.9524 |
| Hull energy (eV/atom) | 9 | 0.2505 | 0.2223 | +0.0282 | 0.1442 | 0.7560 |
| Hull energy (eV/atom) | 10 | 0.7935 | 0.8303 | -0.0368 | 0.2366 | 0.5833 |

## Table S16. Dataset version manifest, composition-exclusion audit, and reproducibility verification

### Table S16a. Archived dataset manifest (`results/dataset_manifest.csv`)

| Dataset | Release / Snapshot | Archive Timestamp (UTC) | Raw Records | Filtered Records | Reduced Compositions | SHA-256 (first 16 hex) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Materials Project (MP) archived snapshot | Local archived snapshot (data/all_materials_data.csv) | 2025-12-16T08:11:01Z | 210,579 | 200,484 | 150,200 | `5b7cf5409c06f42c` |
| BoltzTraP electronic transport archive | Ricci et al. (2017) boltztrap_mp.json.gz (300 K, 10^18 cm^-3) | 2026-12-14T08:44:18Z | 8,924 | 8,924 | 7,380 | `02c8ea59a3805cdd` |
| JARVIS-DFT 3D snapshot | JARVIS-DFT 3D 2022-12-12 snapshot (Figshare 38521619 / jarvis3d.zip) | 2026-12-14T14:19:23Z | 75,993 | 36,200 | 36,200 | `d4c64660e9e1fa45` |
| JARVIS-DFT transfer cohort (processed) | experiment_dec/remaining/external.jsonl (3,247 pools) | 2026-12-15T03:10:37Z | 36,200 | 36,200 | 36,200 | `ba7369c769eedd73` |

### Table S16b. Cross-split reduced-composition exclusion audit (`results/exclusion_audit.json`)

All 13 cross-split reduced-composition overlap checks returned zero overlap (`all_zero_overlap = True`).

| Overlap Check | Shared Reduced Compositions | Status |
| --- | ---: | --- |
| `confirmation_vs_historical_five` | 0 | PASS |
| `confirmation_vs_final_test` | 0 | PASS |
| `confirmation_vs_memory_920` | 0 | PASS |
| `confirmation_vs_memory_2584` | 0 | PASS |
| `confirmation_vs_strong_training` | 0 | PASS |
| `strong_training_vs_historical_five` | 0 | PASS |
| `strong_training_vs_memory_2584` | 0 | PASS |
| `memory_920_vs_final_test` | 0 | PASS |
| `memory_2584_vs_final_test` | 0 | PASS |
| `jarvis_vs_historical_five` | 0 | PASS |
| `jarvis_vs_final_test` | 0 | PASS |
| `jarvis_vs_memory_2584` | 0 | PASS |
| `jarvis_vs_confirmation` | 0 | PASS |

### Table S16c. Programmatic reproduction audit summary (`results/reproduction_audit.csv`)

All 48/48 primary numerical entries reported across Tables 1–6 and Section 3.2 paired confidence intervals were programmatically recomputed from archived stage outputs and matched within tolerance (`<= 1e-4`). The complete item-by-item table is archived in `results/reproduction_audit.csv` and mirrored in `results/reproduction_audit.csv`.
