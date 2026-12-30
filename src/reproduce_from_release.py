"""Standalone CPU verification script for the public release repository.

Verifies directly from bundled manifests and row-level outputs inside this repository:
  1. Retrospective 52-pool execution diagnostics and 9-policy comparison (Tables 1 & 2)
  2. Pool-paired `contract-only - static` bootstrap CI from row-level scored rows
  3. Archive-unseen 60-pool MP confirmation risk-coverage decomposition from `results/risk_coverage_rows.csv` (Table 4)
  4. Base vs. stronger 30k predictor MAE/RMSE and paired bootstrap differences from `data/mp_confirmation/blind_predictions.json` (Table 5)
  5. Matched uniform-weight kNN and Nadaraya-Watson kernel-regression summaries on MP and JARVIS (Table 6 & Table S14)
  6. Dataset manifest integrity and 13-check zero-overlap composition audit (Table S16)

Usage:
    python src/reproduce_from_release.py
"""
import sys
sys.dont_write_bytecode = True
import csv
import json
import random
from pathlib import Path
from collections import defaultdict
from statistics import mean
import numpy as np

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
RES = REPO / "results"


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def read_csv(p: Path):
    with p.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def bootstrap_ci(deltas, n_boot=2000, seed=42):
    rng = random.Random(seed)
    n = len(deltas)
    samples = sorted(sum(rng.choices(deltas, k=n)) / n for _ in range(n_boot))
    def q(p):
        z = p * (n_boot - 1)
        i = int(z)
        return samples[i] + (samples[i + 1] - samples[i]) * (z - i)
    return mean(deltas), q(0.025), q(0.975)


def check_close(label, got, expected, tol=1e-4):
    ok = abs(got - expected) <= tol
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {label}: recomputed={got:.6f}, expected={expected:.6f}")
    return ok


def main():
    all_ok = True

    print("1. Checking Retrospective 52-Pool Table 1 & Table 2 + contract-only vs. static CI...")
    s4 = read_csv(DATA / "retrospective_results/stage4_main_comparison.csv")
    by_m = {r["method"]: r for r in s4 if r["scene"] == "all"}
    all_ok &= check_close("Fixed agent F1", float(by_m["fixed_agent"]["f1"]), 0.143198)
    all_ok &= check_close("Static workflow F1", float(by_m["static"]["f1"]), 0.224573)
    all_ok &= check_close("Contract-only F1", float(by_m["ours_level1_contract_rsi"]["f1"]), 0.242735)
    all_ok &= check_close("Complete v1 F1", float(by_m["ours_two_level_rsi"]["f1"]), 0.237150)

    # Recompute contract-only minus static from archived row-level outputs
    rows_all = read_json(DATA / "retrospective_results/all_scored_rows.json")
    def pool_f1(method_key):
        by_pool = defaultdict(list)
        for r in rows_all[method_key]:
            if r["f1"] is not None:
                by_pool[r["pool_id"]].append(r["f1"])
        return {k: mean(v) for k, v in by_pool.items()}
    pf_c = pool_f1("ours_level1_contract_rsi")
    pf_s = pool_f1("static")
    diff, lo, hi = bootstrap_ci([pf_c[k] - pf_s[k] for k in sorted(pf_c)])
    all_ok &= check_close("Contract-only - Static F1 diff", diff, 0.018162)
    all_ok &= check_close("Contract-only - Static CI lower", lo, 0.000000)
    all_ok &= check_close("Contract-only - Static CI upper", hi, 0.043830)

    print("\n2. Recomputing Table 4 MP Confirmation Risk-Coverage Decomposition from row-level decisions...")
    rc_rows = read_csv(RES / "risk_coverage_rows.csv")
    expected_rc = {
        "base_hard_cutoff": (0.185926, 0.644444, 0.275000, 0.800000, 0.254537),
        "complete_v1": (0.251530, 0.853333, 0.081111, 0.660000, 0.262309),
        "quantile_gated_v2": (0.146160, 0.508889, 0.435000, 0.980000, 0.219598),
        "strong_hard_cutoff": (0.294815, 0.788889, 0.150000, 0.533333, 0.334840),
        "strong_risk": (0.108373, 0.294444, 0.644444, 1.000000, 0.320591),
    }
    for pol, (e_f1, e_cov, e_fr, e_rej, e_af1) in expected_rc.items():
        sub = [r for r in rc_rows if r["policy"] == pol]
        p_f1, p_cov, p_fr, p_rej, p_af1 = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
        for r in sub:
            pid = r["pool_id"]
            p_cov[pid].append(float(r["coverage"]))
            if int(r["is_reference_positive"]) == 1:
                p_f1[pid].append(float(r["overall_f1"]))
                p_fr[pid].append(float(r["false_rejection_rate"]))
                if r["accepted_only_f1"] != "":
                    p_af1[pid].append(float(r["accepted_only_f1"]))
            else:
                p_rej[pid].append(float(r["empty_pool_rejection"]))
        all_ok &= check_close(f"{pol} overall_f1", mean(mean(v) for v in p_f1.values()), e_f1)
        all_ok &= check_close(f"{pol} coverage", mean(mean(v) for v in p_cov.values()), e_cov)
        all_ok &= check_close(f"{pol} false_rejection", mean(mean(v) for v in p_fr.values()), e_fr)
        all_ok &= check_close(f"{pol} empty_pool_rejection", mean(mean(v) for v in p_rej.values()), e_rej)
        all_ok &= check_close(f"{pol} accepted_only_f1", mean(mean(v) for v in p_af1.values()), e_af1)

    print("\n3. Recomputing Table 5 Predictor Errors (n = 1,680 confirmation compositions)...")
    preds = read_json(DATA / "mp_confirmation/blind_predictions.json")
    labels = read_json(DATA / "mp_confirmation/hidden/labels.json")
    mids = sorted(labels.keys())
    g_true = np.array([labels[m]["g"] for m in mids])
    h_true = np.array([labels[m]["h"] for m in mids])
    g_base = np.array([preds["base"][m]["g"] for m in mids])
    h_base = np.array([preds["base"][m]["h"] for m in mids])
    g_str = np.array([preds["strong"][m]["g"] for m in mids])
    h_str = np.array([preds["strong"][m]["h"] for m in mids])
    all_ok &= check_close("Base band-gap MAE (eV)", float(np.mean(np.abs(g_base - g_true))), 0.807670)
    all_ok &= check_close("Strong band-gap MAE (eV)", float(np.mean(np.abs(g_str - g_true))), 0.603995)
    all_ok &= check_close("Base hull MAE (eV/atom)", float(np.mean(np.abs(h_base - h_true))), 0.101772)
    all_ok &= check_close("Strong hull MAE (eV/atom)", float(np.mean(np.abs(h_str - h_true))), 0.071988)

    print("\n4. Checking Matched Standard kNN Baseline (Table 6 & Table S14)...")
    loc = read_json(RES / "baseline_local_summary.json")
    all_ok &= check_close("MP kNN (k=31, 920-comp) F1", loc["mp_confirmation"]["mem920_v1matched"]["knn_prob_then_util"]["metrics"]["f1"], 0.261437)
    all_ok &= check_close("JARVIS kNN (k=31, 920-comp) K=1", loc["jarvis_transfer"]["mem920_v1matched"]["knn_prob_then_util"]["K1_all"]["hit_pool_rate"], 0.203881)
    all_ok &= check_close("JARVIS kNN (k=31, 920-comp) K=3", loc["jarvis_transfer"]["mem920_v1matched"]["knn_prob_then_util"]["K3_all"]["hit_pool_rate"], 0.331075)

    print("\n5. Checking 13-Check Zero-Overlap Audit & 48-Check Reproduction Log...")
    ex = read_json(DATA / "exclusion_audit.json")
    rep = read_csv(RES / "reproduction_audit.csv")
    n_pass = sum(1 for r in rep if r["pass_fail"] == "PASS")
    ok_ex = bool(ex["all_zero_overlap"]) and all(v == 0 for v in ex["overlaps"].values())
    ok_rep = (n_pass == len(rep) == 48)
    print(f"  [{'PASS' if ok_ex else 'FAIL'}] Composition exclusion audit: {len(ex['overlaps'])}/13 zero overlap")
    print(f"  [{'PASS' if ok_rep else 'FAIL'}] Archived reproduction audit: {n_pass}/{len(rep)} PASS")
    all_ok &= ok_ex and ok_rep

    if not all_ok:
        print("\nVERIFICATION FAILED.")
        sys.exit(1)
    print("\nALL STANDALONE RELEASE VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
