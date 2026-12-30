"""Full Pipeline: Pure-CPU Reproduction Audit & Supplementary Analyses for Manuscript v3."""
import sys
sys.dont_write_bytecode = True
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_k] = '1'

import csv
import json
import math
import copy
import hashlib
import datetime
from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import binomtest

import argparse
_ap = argparse.ArgumentParser(add_help=False)
_ap.add_argument("--project-root", type=str, default=str(Path(__file__).resolve().parents[1]))
_known, _ = _ap.parse_known_args()
ROOT = Path(_known.project_root)
PE = ROOT / "paper_eval"
S2 = PE / "stage2"
S4 = PE / "stage4"
S5 = PE / "stage5"
OUT = PE / "cms_manuscript" / "v3_results"
OUT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PE))
sys.path.insert(0, str(S5))
import scorer
import common5
import policy5

SEEDS = [42, 43, 44, 45, 46]
METRICS = ['f1', 'precision', 'recall', 'ndcg', 'hard_rate', 'slot_hit', 'rejection', 'failed', 'evidence']


def read_json(p: Path):
    raw = p.read_text(encoding='utf-8-sig')
    if p.suffix == '.jsonl':
        return [json.loads(line) for line in raw.splitlines() if line.strip()]
    return json.loads(raw)


def write_json(name: str, obj):
    p = OUT / name
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding='utf-8')
    return p


def write_csv(name: str, rows, fieldnames=None):
    p = OUT / name
    if not rows:
        p.write_text("", encoding='utf-8')
        return p
    if fieldnames is None:
        fieldnames = []
        for r in rows:
            for k in r.keys():
                if k not in fieldnames:
                    fieldnames.append(k)
    with p.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return p


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def pool_bootstrap_single(pool_vals: dict, seed: int = 42, n_boot: int = 2000):
    keys = sorted(pool_vals.keys())
    if not keys:
        return dict(n_pools=0, mean=None, lo=None, hi=None)
    arr = np.array([pool_vals[k] for k in keys], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(len(arr), size=(n_boot, len(arr)))
    samples = np.sort(arr[idx].mean(axis=1))
    def q(p):
        z = p * (n_boot - 1)
        i = int(z)
        return float(samples[i] + (samples[i + 1] - samples[i]) * (z - i))
    return dict(n_pools=len(arr), mean=float(arr.mean()), lo=q(0.025), hi=q(0.975))


def pool_bootstrap_diff(pool_a: dict, pool_b: dict, seed: int = 42, n_boot: int = 2000):
    keys = sorted(set(pool_a.keys()) & set(pool_b.keys()))
    if not keys:
        return dict(n_pools=0, difference=None, lo=None, hi=None)
    delta = np.array([pool_a[k] - pool_b[k] for k in keys], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(len(delta), size=(n_boot, len(delta)))
    samples = np.sort(delta[idx].mean(axis=1))
    def q(p):
        z = p * (n_boot - 1)
        i = int(z)
        return float(samples[i] + (samples[i + 1] - samples[i]) * (z - i))
    return dict(n_pools=len(delta), difference=float(delta.mean()), lo=q(0.025), hi=q(0.975))


def jarvis_ci(delta, seed: int = 42, n_boot: int = 2000):
    arr = np.asarray(delta, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(len(arr), size=(n_boot, len(arr)))
    samples = arr[idx].mean(axis=1)
    q = np.quantile(samples, [0.025, 0.975])
    return dict(n_pools=len(arr), difference=float(arr.mean()), lo=float(q[0]), hi=float(q[1]))


# ==============================================================================
# TASK 3.1: REPRODUCTION AUDIT
# ==============================================================================
def run_task_31():
    print("\n=== Task 3.1: Reproduction Audit ===")
    s2_data = read_json(S2 / "sec52_fixed_agent.json")
    s4_rows = read_json(S4 / "all_scored_rows.json")
    s5_blind = read_json(S5 / "blind_scored_rows.json")
    s5_strong = read_json(S5 / "stage5_strong_predictor_metrics.json")

    jarvis_rows = []
    with (S4 / "stage4_jarvis_external_scaling.csv").open('r', encoding='utf-8-sig') as f:
        jarvis_rows = list(csv.DictReader(f))

    def get_jarvis(curve, scene, method, K, seed='mean'):
        for r in jarvis_rows:
            if r['curve'] == curve and r['scene'] == scene and r['method'] == method and int(r['K']) == K and str(r['seed']) == str(seed):
                return float(r['hit_rate'])
        raise KeyError((curve, scene, method, K, seed))

    checks = []
    def add(name, expected, actual, script, src, tol=5e-4):
        diff = abs(float(expected) - float(actual))
        checks.append(dict(
            metric_name=name,
            manuscript_value=expected,
            recomputed_value=round(float(actual), 6),
            abs_diff=round(diff, 8),
            source_script=script,
            source_file=src,
            pass_fail='PASS' if diff <= tol else 'FAIL'
        ))

    # Table 1 & Table 2 (Retrospective 52 pools / 156 tasks)
    add('Table1_fixed_agent_F1', 0.143198, scorer.pool_mean(s4_rows['fixed_agent'], 'f1'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)
    add('Table1_fixed_agent_evidence', 0.762821, scorer.pool_mean(s4_rows['fixed_agent'], 'evidence'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)
    add('Table1_fixed_agent_failed', 0.102564, scorer.pool_mean(s4_rows['fixed_agent'], 'failed'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)
    add('Table1_static_F1', 0.224573, scorer.pool_mean(s4_rows['static'], 'f1'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)
    add('Table1_static_evidence', 0.987179, scorer.pool_mean(s4_rows['static'], 'evidence'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)
    add('Table1_static_failed', 0.012821, scorer.pool_mean(s4_rows['static'], 'failed'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-5)

    # Error counts from Stage 2
    s2_err = s2_data.get('error_counts', {}).get('final_test', {})
    if s2_err:
        if 'wrong_route' in s2_err:
            add('Table1_fixed_wrong_route', 71, s2_err['wrong_route'], 'paper_eval/stage2/run_stage2.py', 'paper_eval/stage2/sec52_fixed_agent.json', 0)
        if 'format_error' in s2_err:
            add('Table1_fixed_format_error', 14, s2_err['format_error'], 'paper_eval/stage2/run_stage2.py', 'paper_eval/stage2/sec52_fixed_agent.json', 0)
        if 'failed_tasks' in s2_err:
            add('Table1_fixed_failed_tasks', 16, s2_err['failed_tasks'], 'paper_eval/stage2/run_stage2.py', 'paper_eval/stage2/sec52_fixed_agent.json', 0)

    # Table 2 policies
    t2_map = [
        ('Table2_failure_driven_F1', 'naive_rsi_failure_driven', 0.1308),
        ('Table2_generic_search_F1', 'generic_search', 0.1493),
        ('Table2_prompt_only_F1', 'prompt_only', 0.2216),
        ('Table2_static_F1', 'static', 0.2246),
        ('Table2_contract_only_F1', 'ours_level1_contract_rsi', 0.2427),
        ('Table2_memory_no_contract_F1', 'ours_level2_memory_rsi_no_contract', 0.1078),
        ('Table2_no_abstention_F1', 'ours_two_level_rsi_no_abstain', 0.2830),
        ('Table2_complete_v1_F1', 'ours_two_level_rsi', 0.2371),
    ]
    for label, key, exp in t2_map:
        add(label, exp, scorer.pool_mean(s4_rows[key], 'f1'), 'paper_eval/stage4/evaluate.py', 'paper_eval/stage4/all_scored_rows.json', 1e-4)

    # Bootstrap CIs in Section 3.2
    for base_name, base_key, exp_diff, exp_lo, exp_hi in [
        ('v1_vs_fixed', 'fixed_agent', 0.0940, 0.0294, 0.1583),
        ('v1_vs_static', 'static', 0.0126, -0.0420, 0.0670),
        ('v1_vs_prompt_only', 'prompt_only', 0.0155, -0.0399, 0.0695),
        ('v1_vs_contract_only', 'ours_level1_contract_rsi', -0.0056, -0.0588, 0.0491),
    ]:
        pb = scorer.paired_bootstrap(s4_rows['ours_two_level_rsi'], s4_rows[base_key], 'f1')
        add(f'Sec32_{base_name}_diff', exp_diff, pb['difference'], 'paper_eval/scorer.py', 'paper_eval/stage4/all_scored_rows.json', 1e-4)
        add(f'Sec32_{base_name}_ci_lo', exp_lo, pb['lo'], 'paper_eval/scorer.py', 'paper_eval/stage4/all_scored_rows.json', 1e-4)
        add(f'Sec32_{base_name}_ci_hi', exp_hi, pb['hi'], 'paper_eval/scorer.py', 'paper_eval/stage4/all_scored_rows.json', 1e-4)

    # Table 3 (MP Confirmation 60 pools / 180 tasks)
    t3_map = [
        ('Table3_base_hard_cutoff', 'static_hard_cutoff', 0.1859, 0.8000),
        ('Table3_strong_hard_cutoff', 'strong_static_hard_cutoff', 0.2948, 0.5333),
        ('Table3_v2_quantile', 'ours_two_level_rsi_v2', 0.1462, 0.9800),
        ('Table3_strong_risk', 'strong_ours_risk_rsi', 0.1084, 1.0000),
        ('Table3_complete_v1', 'ours_two_level_rsi_v1', 0.2515, 0.6600),
    ]
    for label, key, exp_f1, exp_rej in t3_map:
        add(f'{label}_F1', exp_f1, scorer.pool_mean(s5_blind[key], 'f1'), 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/blind_scored_rows.json', 1e-4)
        add(f'{label}_rejection', exp_rej, scorer.pool_mean(s5_blind[key], 'rejection'), 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/blind_scored_rows.json', 1e-4)

    # Table 5 (Stronger predictor)
    add('Table5_base_gap_MAE', 0.807670, s5_strong['base']['g']['mae'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)
    add('Table5_strong_gap_MAE', 0.603995, s5_strong['strong']['g']['mae'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)
    add('Table5_base_hull_MAE', 0.101772, s5_strong['base']['h']['mae'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)
    add('Table5_strong_hull_MAE', 0.071988, s5_strong['strong']['h']['mae'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)
    add('Table5_base_joint_FNR', 0.677228, s5_strong['base']['constraint_fnr']['fnr'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)
    add('Table5_strong_joint_FNR', 0.540594, s5_strong['strong']['constraint_fnr']['fnr'], 'paper_eval/stage5/evaluate5.py', 'paper_eval/stage5/stage5_strong_predictor_metrics.json', 1e-6)

    # Table 6 (JARVIS)
    add('Table6_JARVIS_K1_raw', 0.1746, get_jarvis('budget', 'all', 'raw_hard_ranking', 1), 'paper_eval/stage4/external.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)
    add('Table6_JARVIS_K1_rank_only', 0.1727, get_jarvis('budget_ranking_only', 'all', 'ours_memory', 1), 'paper_eval/stage4/supplement_rank_budget.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)
    add('Table6_JARVIS_K1_frozen_gate', 0.1542, get_jarvis('budget', 'all', 'ours_memory', 1), 'paper_eval/stage4/external.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)
    add('Table6_JARVIS_K3_raw', 0.2618, get_jarvis('budget', 'all', 'raw_hard_ranking', 3), 'paper_eval/stage4/external.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)
    add('Table6_JARVIS_K3_rank_only', 0.3038, get_jarvis('budget_ranking_only', 'all', 'ours_memory', 3), 'paper_eval/stage4/supplement_rank_budget.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)
    add('Table6_JARVIS_K3_frozen_gate', 0.2654, get_jarvis('budget', 'all', 'ours_memory', 3), 'paper_eval/stage4/external.py', 'paper_eval/stage4/stage4_jarvis_external_scaling.csv', 1e-4)

    write_csv('reproduction_audit.csv', checks)
    n_pass = sum(c['pass_fail'] == 'PASS' for c in checks)
    n_fail = len(checks) - n_pass
    print(f"Reproduction audit: {n_pass}/{len(checks)} PASS, {n_fail} FAIL")
    for c in checks:
        if c['pass_fail'] != 'PASS':
            print("  FAIL:", c)
    return checks


# ==============================================================================
# TASK 3.2: MP CONFIRMATION RISK-COVERAGE DECOMPOSITION
# ==============================================================================
def decompose_policy_rows(per_seed_rows_dict):
    """
    per_seed_rows_dict: {seed_str: [scored_row_per_task, ...]}
    Each scored_row has pool_id, task_id, scene, k, raw, f1, rejection, failed.
    Returns:
      - task_level_rows: one row per task averaging across seeds
      - seed_pool_agg: per-seed pool means for accepted_only_f1 transparency
    """
    seeds = sorted(per_seed_rows_dict.keys())
    n_tasks = len(per_seed_rows_dict[seeds[0]])
    task_rows = []
    for idx in range(n_tasks):
        srows = [per_seed_rows_dict[s][idx] for s in seeds]
        base = srows[0]
        is_pos = base['f1'] is not None
        cov_vals = [1.0 if r['raw'] > 0 else 0.0 for r in srows]
        f_rej_vals = [(1.0 if r['raw'] == 0 else 0.0) for r in srows] if is_pos else []
        e_rej_vals = [r['rejection'] for r in srows if r['rejection'] is not None]
        ov_f1_vals = [r['f1'] for r in srows if r['f1'] is not None]
        acc_f1_vals = [r['f1'] for r in srows if (r['f1'] is not None and r['raw'] > 0)]
        task_rows.append(dict(
            pool_id=base['pool_id'],
            task_id=base['task_id'],
            scene=base['scene'],
            k=base['k'],
            is_reference_positive=int(is_pos),
            n_seeds=len(seeds),
            n_seeds_accepted=int(sum(cov_vals)),
            coverage=mean(cov_vals),
            false_rejection_rate=mean(f_rej_vals) if is_pos else None,
            empty_pool_rejection=mean(e_rej_vals) if e_rej_vals else None,
            overall_f1=mean(ov_f1_vals) if is_pos else None,
            accepted_only_f1=mean(acc_f1_vals) if acc_f1_vals else None,
        ))
    return task_rows


def summarize_rc(task_rows, scene_filter='all'):
    rows = [r for r in task_rows if scene_filter == 'all' or r['scene'] == scene_filter]
    out = {}
    for metric in ['overall_f1', 'coverage', 'false_rejection_rate', 'empty_pool_rejection', 'accepted_only_f1']:
        by_pool = defaultdict(list)
        n_inst = 0
        for r in rows:
            if r[metric] is not None:
                by_pool[r['pool_id']].append(r[metric])
                n_inst += 1
        pool_means = {pid: mean(vs) for pid, vs in by_pool.items()}
        bs = pool_bootstrap_single(pool_means)
        out[metric] = dict(
            estimate=bs['mean'],
            ci_lo=bs['lo'],
            ci_hi=bs['hi'],
            n_pools=bs['n_pools'],
            n_instances=n_inst,
            pool_means=pool_means,
        )
    return out


def run_task_32():
    print("\n=== Task 3.2: MP Confirmation Risk-Coverage Decomposition ===")
    s5_blind = read_json(S5 / "blind_scored_rows.json")
    s5_indiv = read_json(S5 / "blind_individual.json")
    s5_details = read_json(S5 / "blind_details.json")
    ts = read_json(S5 / "blind_mp_test" / "tasks.jsonl")
    ans = {r['task_id']: r for r in read_json(S5 / "blind_mp_test" / "hidden" / "answers.jsonl")}
    preds = read_json(S5 / "blind_predictions.json")
    freeze = read_json(S5 / "freeze.json")
    mem_exp = read_json(S5 / "memory_bank_expanded.json")['records']
    mem_str = read_json(S5 / "memory_bank_strong.json")['records']

    policy_per_seed = {
        'base_hard_cutoff': {'fixed': s5_blind['static_hard_cutoff']},
        'complete_v1': s5_indiv['ours_two_level_rsi_v1'],
        'quantile_gated_v2': s5_indiv['ours_two_level_rsi_v2'],
        'strong_hard_cutoff': {'fixed': s5_blind['strong_static_hard_cutoff']},
        'strong_risk': s5_indiv['strong_ours_risk_rsi'],
    }

    all_row_records = []
    policy_task_rows = {}
    summary_rows = []

    for pname, seed_dict in policy_per_seed.items():
        trows = decompose_policy_rows(seed_dict)
        policy_task_rows[pname] = trows
        for r in trows:
            all_row_records.append(dict(policy=pname, **r))

        for scene in ('all', 'S2', 'S6'):
            sm = summarize_rc(trows, scene)
            for metric, info in sm.items():
                summary_rows.append(dict(
                    record='metric',
                    policy=pname,
                    baseline='',
                    scene=scene,
                    metric=metric,
                    estimate=round(info['estimate'], 6) if info['estimate'] is not None else '',
                    ci_lo=round(info['ci_lo'], 6) if info['ci_lo'] is not None else '',
                    ci_hi=round(info['ci_hi'], 6) if info['ci_hi'] is not None else '',
                    n_pools=info['n_pools'],
                    n_instances=info['n_instances'],
                ))

    # Pairwise pool-paired bootstrap differences
    pairs = [
        ('quantile_gated_v2', 'complete_v1'),
        ('quantile_gated_v2', 'base_hard_cutoff'),
        ('complete_v1', 'base_hard_cutoff'),
        ('strong_risk', 'strong_hard_cutoff'),
        ('strong_hard_cutoff', 'base_hard_cutoff'),
    ]
    for pa, pb in pairs:
        for scene in ('all', 'S2', 'S6'):
            sa = summarize_rc(policy_task_rows[pa], scene)
            sb = summarize_rc(policy_task_rows[pb], scene)
            for metric in ['overall_f1', 'coverage', 'false_rejection_rate', 'empty_pool_rejection', 'accepted_only_f1']:
                diff = pool_bootstrap_diff(sa[metric]['pool_means'], sb[metric]['pool_means'])
                summary_rows.append(dict(
                    record='paired_diff',
                    policy=pa,
                    baseline=pb,
                    scene=scene,
                    metric=metric,
                    estimate=round(diff['difference'], 6) if diff['difference'] is not None else '',
                    ci_lo=round(diff['lo'], 6) if diff['lo'] is not None else '',
                    ci_hi=round(diff['hi'], 6) if diff['hi'] is not None else '',
                    n_pools=diff['n_pools'],
                    n_instances='',
                ))

    # Also compute exact per-seed accepted_only_f1 sensitivity check (for strict transparency)
    per_seed_acc_check = {}
    for pname in ('complete_v1', 'quantile_gated_v2', 'strong_risk'):
        seed_vals = []
        seed_n_pools = []
        for s, rows in policy_per_seed[pname].items():
            by_p = defaultdict(list)
            for r in rows:
                if r['f1'] is not None and r['raw'] > 0:
                    by_p[r['pool_id']].append(r['f1'])
            pm = {pid: mean(vs) for pid, vs in by_p.items()}
            seed_vals.append(mean(pm.values()) if pm else None)
            seed_n_pools.append(len(pm))
        per_seed_acc_check[pname] = dict(
            per_seed_accepted_only_f1=[round(x, 6) if x is not None else None for x in seed_vals],
            mean_across_seeds=round(mean([x for x in seed_vals if x is not None]), 6),
            per_seed_accepted_pools=seed_n_pools,
        )

    # Empirical threshold sweep using archived blind_details probabilities for v2 and strong_risk
    sweep_rows = []
    for method_key, label, bank, pred_key, pol_dict in [
        ('ours_two_level_rsi_v2', 'v2_base_sweep', mem_exp, 'base', freeze['policies']),
        ('strong_ours_risk_rsi', 'v2_strong_sweep', mem_str, 'strong', freeze['strong_policies']),
    ]:
        vsall = preds[pred_key]
        det_by_seed = s5_details[method_key]
        for tau_val in [0.0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7]:
            seed_rows = {}
            for s in map(str, SEEDS):
                p = pol_dict[s]['policy']
                det_map = {d['task_id']: d for d in det_by_seed[s]}
                rows_s = []
                for t in ts:
                    tid = t['task_id']
                    pr = det_map[tid]['probabilities']
                    ma = det_map[tid]['max_probability']
                    vv = {i: vsall[i] for i in t['ids']}
                    if ma < tau_val:
                        ids = []
                    else:
                        hardrank = common5.solve5(t, vv)['top']
                        keep = [i for i in hardrank if pr[i] >= p['high_conf']]
                        rel = policy5.utilities(t, vv)
                        rec = sorted((i for i in rel if i not in keep),
                                     key=lambda i: (-pr[i] * (p['w0'] + (1 - p['w0']) * rel[i]), -pr[i], i))
                        ids = (keep + rec)[:t['k']]
                    sc = scorer.score(ans[tid], ids)
                    sc.update(scene=t['scene'], k=t['k'], ids=ids)
                    rows_s.append(sc)
                seed_rows[s] = rows_s
            trows = decompose_policy_rows(seed_rows)
            sm = summarize_rc(trows, 'all')
            sweep_rows.append(dict(
                method=label,
                tau=tau_val,
                overall_f1=round(sm['overall_f1']['estimate'], 6),
                coverage=round(sm['coverage']['estimate'], 6),
                false_rejection_rate=round(sm['false_rejection_rate']['estimate'], 6),
                empty_pool_rejection=round(sm['empty_pool_rejection']['estimate'], 6),
                accepted_only_f1=round(sm['accepted_only_f1']['estimate'], 6) if sm['accepted_only_f1']['estimate'] is not None else '',
                accepted_pools=sm['accepted_only_f1']['n_pools'],
            ))

    write_csv('risk_coverage_rows.csv', all_row_records)
    write_csv('risk_coverage_summary.csv', summary_rows)
    write_csv('risk_coverage_sweep.csv', sweep_rows)
    write_json('risk_coverage_per_seed_check.json', per_seed_acc_check)

    print("MP Confirmation Risk-Coverage (all scenes):")
    for pname in policy_per_seed:
        sm = summarize_rc(policy_task_rows[pname], 'all')
        print(f"  {pname:20s} | F1={sm['overall_f1']['estimate']:.4f} | Cov={sm['coverage']['estimate']:.4f} "
              f"| FalseRej={sm['false_rejection_rate']['estimate']:.4f} | EmptyRej={sm['empty_pool_rejection']['estimate']:.4f} "
              f"| AccOnlyF1={sm['accepted_only_f1']['estimate']:.4f} (pools={sm['accepted_only_f1']['n_pools']})")
    return summary_rows, per_seed_acc_check


# ==============================================================================
# TASK 3.3: MATCHED kNN & KERNEL-REGRESSION BASELINES (MP + JARVIS)
# ==============================================================================
def local_estimator_probs(t, vs, mem, kind, param):
    """
    Standard local estimator in identical prediction space with exact query-pool composition exclusion.
    kind: 'knn' (param=k, uniform weights) or 'kernel' (param=bandwidth, full Nadaraya-Watson Gaussian kernel).
    """
    excluded = {v['key'] for v in vs.values()}
    car = t['constraints']['carrier']
    scene = t['scene']
    h = [r for r in mem if r['comp'] not in excluded and (not car or ('m_' + car in r['p'] and 'm_' + car in r['y']))]
    if scene == 'S3':
        h = [r for r in h if all(k in r['y'] for k in ('m_p', 'm_n', 's_p', 's_n', 'pf_p', 'pf_n'))]
    if not h:
        return {i: 0.0 for i in vs}

    def vec(v):
        base = [v['g'] / 0.5, v['h'] / 0.05]
        if car and scene == 'S6':
            base.append(math.log1p(max(0.0, v['m_' + car])))
        return base

    X = np.array([vec(r['p']) for r in h], dtype=float)
    Y = np.array([common5.hard(t, dict(r['y'], elements=r.get('elements', r['y'].get('elements', [])))) for r in h], dtype=float)
    out = {}
    for i, v in vs.items():
        if not common5.allowed(t, v):
            out[i] = 0.0
            continue
        if scene == 'S3':
            c = t['constraints']
            if v['m_' + car] > c['mass_max'] or abs(v['s_' + car]) < c['min_abs_seebeck'] or v['pf_' + car] < c['min_pf']:
                out[i] = 0.0
                continue
        d2 = np.sum((X - vec(v)) ** 2, axis=1)
        if kind == 'knn':
            k = min(int(param), len(h))
            idx = np.argsort(d2, kind='stable')[:k]
            out[i] = float(Y[idx].mean())
        else:
            bw = float(param)
            z = -d2 / (2.0 * bw * bw)
            w = np.exp(z - z.max())
            out[i] = float((w @ Y) / w.sum())
    return out


def eval_local_on_tasks(tasks_list, vsall, ans_map, mem, kind, param, rank_mode='prob_then_util'):
    """
    rank_mode='prob_then_util': pure local estimator (descending p_hat, ties broken by predicted utility then ID).
    rank_mode='prob_times_util': probability * (0.5 + 0.5 * utility) matching Section 2.4 mixing.
    """
    rows = []
    for t in tasks_list:
        vv = {i: vsall[i] for i in t['ids']}
        pr = local_estimator_probs(t, vv, mem, kind, param)
        rel = policy5.utilities(t, vv)
        allowed_ids = list(rel.keys())
        if rank_mode == 'prob_then_util':
            ids = sorted(allowed_ids, key=lambda i: (-pr[i], -rel[i], i))[:t['k']]
        else:
            ids = sorted(allowed_ids, key=lambda i: (-pr[i] * (0.5 + 0.5 * rel[i]), -pr[i], i))[:t['k']]
        sc = scorer.score(ans_map[t['task_id']], ids)
        sc.update(scene=t['scene'], k=t['k'], ids=ids, evidence=1)
        rows.append(sc)
    return rows


def run_task_33():
    print("\n=== Task 3.3: Matched kNN & Kernel-Regression Baselines ===")
    # Load select split (for strictly leak-free hyperparameter selection)
    sel_tasks = read_json(S2 / "agent_benchmark" / "select" / "tasks.jsonl")
    sel_ans = {r['task_id']: r for r in read_json(S2 / "agent_benchmark" / "select" / "hidden" / "answers.jsonl")}
    sel_db = common5.cached('select')
    sel_vs = {i: common5.predictions(x) for i, x in sel_db.items()}

    # Load MP confirmation (60 pools / 180 tasks)
    mp_tasks = read_json(S5 / "blind_mp_test" / "tasks.jsonl")
    mp_ans = {r['task_id']: r for r in read_json(S5 / "blind_mp_test" / "hidden" / "answers.jsonl")}
    mp_vs = read_json(S5 / "blind_predictions.json")['base']
    s5_blind = read_json(S5 / "blind_scored_rows.json")

    mem_920 = read_json(S4 / "memory_bank.json")['records']
    mem_2584 = read_json(S5 / "memory_bank_expanded.json")['records']

    knn_grid = [5, 11, 21, 31, 51, 75]
    kern_grid = [0.25, 0.5, 1.0, 1.5, 2.0, 3.0]

    summary = {'select_grid_search': {}, 'mp_confirmation': {}, 'jarvis_transfer': {}}
    knn_csv_rows = []
    kern_csv_rows = []

    selected_params = {}
    for bank_name, mem in [('mem920_v1matched', mem_920), ('mem2584_v2matched', mem_2584)]:
        summary['select_grid_search'][bank_name] = {'knn': [], 'kernel': []}
        # Select kNN on select split
        best_k = None
        best_k_f1 = -1.0
        for k in knn_grid:
            rows = eval_local_on_tasks(sel_tasks, sel_vs, sel_ans, mem, 'knn', k, 'prob_then_util')
            f1 = scorer.pool_mean(rows, 'f1')
            summary['select_grid_search'][bank_name]['knn'].append(dict(k=k, select_f1=round(f1, 6)))
            if f1 > best_k_f1:
                best_k_f1 = f1
                best_k = k

        # Select Kernel Regression on select split
        best_bw = None
        best_bw_f1 = -1.0
        for bw in kern_grid:
            rows = eval_local_on_tasks(sel_tasks, sel_vs, sel_ans, mem, 'kernel', bw, 'prob_then_util')
            f1 = scorer.pool_mean(rows, 'f1')
            summary['select_grid_search'][bank_name]['kernel'].append(dict(bandwidth=bw, select_f1=round(f1, 6)))
            if f1 > best_bw_f1:
                best_bw_f1 = f1
                best_bw = bw

        selected_params[bank_name] = dict(k=best_k, k_select_f1=best_k_f1, bw=best_bw, bw_select_f1=best_bw_f1)
        print(f"  [{bank_name}] Selected on select split: kNN k={best_k} (select F1={best_k_f1:.4f}), "
              f"Kernel bw={best_bw} (select F1={best_bw_f1:.4f})")

        # Evaluate selected models on MP confirmation (both pure prob_then_util and prob_times_util)
        summary['mp_confirmation'][bank_name] = {}
        for kind, param, csv_sink in [('knn', best_k, knn_csv_rows), ('kernel', best_bw, kern_csv_rows)]:
            for rmode in ('prob_then_util', 'prob_times_util'):
                m_rows = eval_local_on_tasks(mp_tasks, mp_vs, mp_ans, mem, kind, param, rmode)
                trows = decompose_policy_rows({'fixed': m_rows})
                sm = summarize_rc(trows, 'all')
                m_metrics = {k: scorer.pool_mean(m_rows, k) for k in ['f1', 'precision', 'recall', 'ndcg', 'slot_hit', 'hard_rate', 'rejection']}
                key = f"{kind}_{rmode}"
                # Paired CIs vs v1, v2, base_hard_cutoff
                diffs = {}
                for bname, bkey in [('complete_v1', 'ours_two_level_rsi_v1'), ('quantile_gated_v2', 'ours_two_level_rsi_v2'), ('base_hard_cutoff', 'static_hard_cutoff')]:
                    pb = scorer.paired_bootstrap(m_rows, s5_blind[bkey], 'f1')
                    diffs[f"minus_{bname}_f1"] = dict(difference=round(pb['difference'], 6), lo=round(pb['lo'], 6), hi=round(pb['hi'], 6), n_pools=pb['n_pools'])
                entry = dict(
                    dataset='MP_confirmation',
                    memory_bank=bank_name,
                    estimator=kind,
                    selected_param=param,
                    rank_mode=rmode,
                    f1=round(m_metrics['f1'], 6),
                    precision=round(m_metrics['precision'], 6),
                    recall=round(m_metrics['recall'], 6),
                    ndcg=round(m_metrics['ndcg'], 6),
                    slot_hit=round(m_metrics['slot_hit'], 6),
                    coverage=round(sm['coverage']['estimate'], 6),
                    false_rejection_rate=round(sm['false_rejection_rate']['estimate'], 6),
                    empty_pool_rejection=round(sm['empty_pool_rejection']['estimate'], 6),
                    accepted_only_f1=round(sm['accepted_only_f1']['estimate'], 6),
                    diff_vs_v1_f1=diffs['minus_complete_v1_f1']['difference'],
                    diff_vs_v1_lo=diffs['minus_complete_v1_f1']['lo'],
                    diff_vs_v1_hi=diffs['minus_complete_v1_f1']['hi'],
                    diff_vs_base_f1=diffs['minus_base_hard_cutoff_f1']['difference'],
                    diff_vs_base_lo=diffs['minus_base_hard_cutoff_f1']['lo'],
                    diff_vs_base_hi=diffs['minus_base_hard_cutoff_f1']['hi'],
                )
                csv_sink.append(entry)
                summary['mp_confirmation'][bank_name][key] = dict(metrics=m_metrics, risk_coverage={k: v['estimate'] for k, v in sm.items()}, paired_diffs=diffs)
                print(f"    MP {bank_name} {key:24s}: F1={m_metrics['f1']:.4f} (vs v1: {diffs['minus_complete_v1_f1']['difference']:+.4f} "
                      f"[{diffs['minus_complete_v1_f1']['lo']:+.4f}, {diffs['minus_complete_v1_f1']['hi']:+.4f}])")

    # JARVIS external transfer (36,200 compositions / 3,247 pools)
    print("  Evaluating kNN & Kernel Regression on JARVIS 36,200 compositions (3,247 pools)...")
    ext_items = read_json(ROOT / "experiment_dec" / "remaining" / "external.jsonl")
    assert len(ext_items) == 36200
    s4_freeze = read_json(S4 / "freeze.json")

    def good_jarvis(a, scene):
        return ((a[..., 0] > 0) & (a[..., 0] <= 1) & (a[..., 1] <= 0.05)) if scene == 'narrow' else ((a[..., 0] >= 2.5) & (a[..., 0] <= 10) & (a[..., 1] <= 0.05))

    # Pre-group JARVIS pools identically to stage4/external.py
    jarvis_scenes = {}
    for scene, size, n in [('narrow', 12, 2556), ('wide', 8, 691)]:
        groups = defaultdict(list)
        for r in ext_items:
            if r['scene'] == scene:
                groups[r['pool']].append(r)
        pids = sorted(groups)
        flat = [r for pid in pids for r in groups[pid]]
        P = np.array([r['p'] for r in flat], dtype=float)
        Y = np.array([r['y'] for r in flat], dtype=float)
        truth = good_jarvis(Y, scene)
        lo, hi = (0, 1) if scene == 'narrow' else (2.5, 10)
        margin = np.stack([(P[:, 0] - lo) / 0.5, (hi - P[:, 0]) / 0.5, (0.05 - P[:, 1]) / 0.05], axis=1)
        violation = np.maximum(0, -margin).sum(axis=1)
        minimum = margin.min(axis=1)
        raw_orders = [sorted(range(b * size, (b + 1) * size), key=lambda j: (violation[j], -minimum[j], flat[j]['mid'])) for b in range(n)]
        rel = np.zeros(len(P))
        for b in range(n):
            idx = np.arange(b * size, (b + 1) * size)
            columns = [P[idx, 0] if scene == 'wide' else -np.abs(P[idx, 0] - 0.5), -P[idx, 1]]
            rel[idx] = sum(np.array([sum(2 * (a < v) + (a == v) for a in col) - 1 for v in col]) for col in columns) / (4 * (size - 1))
        jarvis_scenes[scene] = dict(size=size, n=n, pids=pids, flat=flat, P=P, truth=truth, raw_orders=raw_orders, rel=rel)

    # Also recompute exact 5-seed experience_heuristic (rank-only, tau=0) per-pool hits on JARVIS for exact paired comparisons
    heur_hits = {K: {'narrow': [], 'wide': [], 'all': []} for K in (1, 3)}
    raw_hits_all = {K: {} for K in (1, 3)}
    for scene in ('narrow', 'wide'):
        sc = jarvis_scenes[scene]
        size, n, P, truth, rel, flat = sc['size'], sc['n'], sc['P'], sc['truth'], sc['rel'], sc['flat']
        X920 = np.array([[r['p']['g'], r['p']['h']] for r in mem_920], dtype=float)
        MY920 = np.array([[r['y']['g'], r['y']['h']] for r in mem_920], dtype=float)
        elig920 = good_jarvis(MY920, scene).astype(float)
        for K in (1, 3):
            raw_hits_all[K][scene] = np.array([int(truth[o[:K]].sum() > 0) for o in sc['raw_orders']], dtype=float)
        for seed in SEEDS:
            cfg = s4_freeze['policies'][str(seed)]
            units = np.array([0.5 * cfg['scale_g'], 0.05 * cfg['scale_h']])
            tree = cKDTree(X920 / units)
            k = min(cfg['k'], len(X920))
            dist, idx = tree.query(P / units, k=k, workers=1)
            weights = np.exp(-np.minimum(dist ** 2 / (2 * cfg['bandwidth'] ** 2), 700))
            den = weights.sum(axis=1, keepdims=True)
            weights = np.where(den > 1e-280, weights / np.maximum(den, 1e-280), np.ones_like(weights) / k)
            probs = (weights * elig920[idx]).sum(axis=1)
            if cfg['soft_mix']:
                pseudo = np.maximum(P[:, None, :] + MY920[idx] - X920[idx], 0)
                soft = (weights * good_jarvis(pseudo, scene)).sum(axis=1)
                probs = (1 - cfg['soft_mix']) * probs + cfg['soft_mix'] * soft
            utility = probs * (cfg['w0'] + (1 - cfg['w0']) * rel)
            orders = [sorted(range(b * size, (b + 1) * size), key=lambda j: (-utility[j], -probs[j], flat[j]['mid'])) for b in range(n)]
            for K in (1, 3):
                heur_hits[K][scene].append(np.array([int(truth[o[:K]].sum() > 0) for o in orders], dtype=float))
    for K in (1, 3):
        raw_hits_all[K]['all'] = np.concatenate([raw_hits_all[K]['narrow'], raw_hits_all[K]['wide']])
        for s_idx in range(len(SEEDS)):
            heur_hits[K]['all'].append(np.concatenate([heur_hits[K]['narrow'][s_idx], heur_hits[K]['wide'][s_idx]]))
        for scene in ('narrow', 'wide', 'all'):
            heur_hits[K][scene] = np.array(heur_hits[K][scene])  # shape (5, n_pools)

    # Now evaluate selected kNN and Kernel Regression on JARVIS
    for bank_name, mem in [('mem920_v1matched', mem_920), ('mem2584_v2matched', mem_2584)]:
        summary['jarvis_transfer'][bank_name] = {}
        X_mem = np.array([[r['p']['g'], r['p']['h']] for r in mem], dtype=float)
        MY_mem = np.array([[r['y']['g'], r['y']['h']] for r in mem], dtype=float)
        units = np.array([0.5, 0.05])
        Xs = X_mem / units
        tree = cKDTree(Xs)

        for kind, param, csv_sink in [
            ('knn', selected_params[bank_name]['k'], knn_csv_rows),
            ('kernel', selected_params[bank_name]['bw'], kern_csv_rows),
        ]:
            for rmode in ('prob_then_util', 'prob_times_util'):
                scene_hits = {K: {} for K in (1, 3)}
                for scene in ('narrow', 'wide'):
                    sc = jarvis_scenes[scene]
                    size, n, P, truth, rel, flat = sc['size'], sc['n'], sc['P'], sc['truth'], sc['rel'], sc['flat']
                    elig = good_jarvis(MY_mem, scene).astype(float)
                    Ps = P / units
                    if kind == 'knn':
                        dist, idx = tree.query(Ps, k=min(int(param), len(Xs)), workers=1)
                        probs = elig[idx].mean(axis=1)
                    else:
                        # Exact Nadaraya-Watson over all memory points in batches to keep RAM tiny
                        bw2 = 2.0 * (float(param) ** 2)
                        probs = np.zeros(len(Ps), dtype=float)
                        bs = 2048
                        for start in range(0, len(Ps), bs):
                            end = min(len(Ps), start + bs)
                            diff = Ps[start:end, None, :] - Xs[None, :, :]
                            d2 = (diff ** 2).sum(axis=2)
                            z = -d2 / bw2
                            z -= z.max(axis=1, keepdims=True)
                            w = np.exp(z)
                            probs[start:end] = (w @ elig) / w.sum(axis=1)
                    if rmode == 'prob_then_util':
                        orders = [sorted(range(b * size, (b + 1) * size), key=lambda j: (-probs[j], -rel[j], flat[j]['mid'])) for b in range(n)]
                    else:
                        util = probs * (0.5 + 0.5 * rel)
                        orders = [sorted(range(b * size, (b + 1) * size), key=lambda j: (-util[j], -probs[j], flat[j]['mid'])) for b in range(n)]
                    for K in (1, 3):
                        scene_hits[K][scene] = np.array([int(truth[o[:K]].sum() > 0) for o in orders], dtype=float)
                for K in (1, 3):
                    scene_hits[K]['all'] = np.concatenate([scene_hits[K]['narrow'], scene_hits[K]['wide']])

                key = f"{kind}_{rmode}"
                summary['jarvis_transfer'][bank_name][key] = {}
                for K in (1, 3):
                    for scene in ('all', 'narrow', 'wide'):
                        vec_est = scene_hits[K][scene]
                        vec_raw = raw_hits_all[K][scene]
                        vec_heur_mean = heur_hits[K][scene].mean(axis=0)
                        ci_raw = jarvis_ci(vec_est - vec_raw)
                        ci_heur = jarvis_ci(vec_est - vec_heur_mean)
                        wins_r = int(((vec_est > 0) & (vec_raw == 0)).sum())
                        loss_r = int(((vec_est == 0) & (vec_raw > 0)).sum())
                        p_raw = float(binomtest(wins_r, wins_r + loss_r, 0.5).pvalue) if (wins_r + loss_r) else 1.0

                        rec = dict(
                            dataset=f'JARVIS_K{K}_{scene}',
                            memory_bank=bank_name,
                            estimator=kind,
                            selected_param=param,
                            rank_mode=rmode,
                            hit_pool_rate=round(float(vec_est.mean()), 6),
                            raw_hit_pool_rate=round(float(vec_raw.mean()), 6),
                            heur_hit_pool_rate=round(float(vec_heur_mean.mean()), 6),
                            diff_vs_raw=round(ci_raw['difference'], 6),
                            diff_vs_raw_lo=round(ci_raw['lo'], 6),
                            diff_vs_raw_hi=round(ci_raw['hi'], 6),
                            mcnemar_wins_vs_raw=wins_r,
                            mcnemar_losses_vs_raw=loss_r,
                            mcnemar_p_vs_raw=p_raw,
                            diff_vs_heur=round(ci_heur['difference'], 6),
                            diff_vs_heur_lo=round(ci_heur['lo'], 6),
                            diff_vs_heur_hi=round(ci_heur['hi'], 6),
                            n_pools=len(vec_est),
                        )
                        csv_sink.append(rec)
                        summary['jarvis_transfer'][bank_name][key][f'K{K}_{scene}'] = rec
                        if scene == 'all':
                            print(f"    JARVIS {bank_name} {key:24s} K={K}: hit={vec_est.mean():.4f} "
                                  f"(vs raw {ci_raw['difference']:+.4f} [{ci_raw['lo']:+.4f},{ci_raw['hi']:+.4f}]; "
                                  f"vs heur {ci_heur['difference']:+.4f} [{ci_heur['lo']:+.4f},{ci_heur['hi']:+.4f}])")

    write_csv('baseline_knn.csv', knn_csv_rows)
    write_csv('baseline_kernel.csv', kern_csv_rows)
    write_json('baseline_local_summary.json', summary)
    return summary


# ==============================================================================
# TASK 3.4: CONTRACT-ONLY VS STATIC PAIRED CI & FULL 9x9 PAIRWISE MATRIX
# ==============================================================================
def run_task_34():
    print("\n=== Task 3.4: contract-only vs static Paired CI & 9x9 Pairwise Matrix ===")
    s4_rows = read_json(S4 / "all_scored_rows.json")
    cs_res = {}
    for scene in ('all', 'S6', 'S2', 'S3'):
        cs_res[scene] = {}
        a = [r for r in s4_rows['ours_level1_contract_rsi'] if scene == 'all' or r['scene'] == scene]
        b = [r for r in s4_rows['static'] if scene == 'all' or r['scene'] == scene]
        for m in METRICS:
            if scorer.pool_mean(a, m) is not None and scorer.pool_mean(b, m) is not None:
                pb = scorer.paired_bootstrap(a, b, m)
                cs_res[scene][m] = dict(
                    contract_only=round(scorer.pool_mean(a, m), 6),
                    static=round(scorer.pool_mean(b, m), 6),
                    difference=round(pb['difference'], 6),
                    ci_lo=round(pb['lo'], 6),
                    ci_hi=round(pb['hi'], 6),
                    n_pools=pb['n_pools'],
                    excludes_zero=bool(pb['lo'] > 0 or pb['hi'] < 0),
                )
    write_json('contract_vs_static_ci.json', cs_res)
    print(f"  contract_only - static (all, F1): {cs_res['all']['f1']['difference']:+.6f} "
          f"95% CI [{cs_res['all']['f1']['ci_lo']:+.6f}, {cs_res['all']['f1']['ci_hi']:+.6f}] "
          f"(excludes_zero={cs_res['all']['f1']['excludes_zero']})")

    # Full 9x9 pairwise matrix for Supplementary Table S2
    order = [
        'fixed_agent', 'naive_rsi_failure_driven', 'generic_search',
        'prompt_only', 'static', 'ours_level1_contract_rsi',
        'ours_level2_memory_rsi_no_contract', 'ours_two_level_rsi_no_abstain',
        'ours_two_level_rsi',
    ]
    mat_rows = []
    for pa in order:
        for pb in order:
            if pa == pb:
                continue
            for metric in ('f1', 'slot_hit', 'rejection'):
                res = scorer.paired_bootstrap(s4_rows[pa], s4_rows[pb], metric)
                mat_rows.append(dict(
                    policy_a=pa,
                    policy_b=pb,
                    metric=metric,
                    difference=round(res['difference'], 6),
                    ci_lo=round(res['lo'], 6),
                    ci_hi=round(res['hi'], 6),
                    n_pools=res['n_pools'],
                    excludes_zero=int(res['lo'] > 0 or res['hi'] < 0),
                ))
    write_csv('retrospective_pairwise_matrix.csv', mat_rows)
    return cs_res


# ==============================================================================
# TASK 3.5: STRONGER-PREDICTOR CALIBRATION & INTERVAL COVERAGE DIAGNOSTIC
# ==============================================================================
def run_task_35():
    print("\n=== Task 3.5: Stronger-Predictor Calibration & Interval Coverage Diagnostic ===")
    mem_base = read_json(S5 / "memory_bank_expanded.json")['records']
    mem_strong = read_json(S5 / "memory_bank_strong.json")['records']
    blind_preds = read_json(S5 / "blind_predictions.json")
    blind_labels = read_json(S5 / "blind_mp_test" / "hidden" / "labels.json")

    cal_base = [r for r in mem_base if r['split'] == 'calibration']
    cal_strong = [r for r in mem_strong if r['split'] == 'calibration']
    assert len(cal_base) == len(cal_strong) == 1664

    diag = {'calibration_n': len(cal_base), 'confirmation_n': len(blind_labels), 'models': {}}
    for model_name, cal_recs, b_pred_map in [
        ('base', cal_base, blind_preds['base']),
        ('strong', cal_strong, blind_preds['strong']),
    ]:
        diag['models'][model_name] = {}
        for prop, thresh, op_desc in [('g', 3.0, 'gap >= 3.0 eV'), ('h', 0.05, 'hull <= 0.05 eV/atom')]:
            cal_res = np.sort(np.abs(np.array([r['y'][prop] - r['p'][prop] for r in cal_recs], dtype=float)))
            n_cal = len(cal_res)
            rank_90 = math.ceil((n_cal + 1) * 0.90)
            q90 = float(cal_res[min(rank_90 - 1, n_cal - 1)])

            y_true = np.array([blind_labels[mid][prop] for mid in sorted(blind_labels)], dtype=float)
            y_pred = np.array([b_pred_map[mid][prop] for mid in sorted(blind_labels)], dtype=float)
            err = y_pred - y_true
            abs_err = np.abs(err)
            lo = np.maximum(0.0, y_pred - q90)
            hi = y_pred + q90
            covered = (y_true >= lo) & (y_true <= hi)
            crosses = (lo <= thresh) & (hi >= thresh)
            widths = hi - lo

            # Decile calibration bins (by predicted value)
            order_idx = np.argsort(y_pred)
            bins = []
            for b in range(10):
                sl = order_idx[b * len(y_pred) // 10: (b + 1) * len(y_pred) // 10]
                bins.append(dict(
                    decile=b + 1,
                    n=int(len(sl)),
                    mean_pred=round(float(y_pred[sl].mean()), 6),
                    mean_true=round(float(y_true[sl].mean()), 6),
                    mean_signed_err=round(float(err[sl].mean()), 6),
                    mae=round(float(abs_err[sl].mean()), 6),
                    coverage_90=round(float(covered[sl].mean()), 6),
                ))

            diag['models'][model_name][prop] = dict(
                threshold_checked=op_desc,
                calibration_q90_radius=round(q90, 6),
                confirmation_mae=round(float(abs_err.mean()), 6),
                confirmation_rmse=round(float(np.sqrt(np.mean(err ** 2))), 6),
                confirmation_mean_signed_bias=round(float(err.mean()), 6),
                empirical_90_coverage=round(float(covered.mean()), 6),
                median_interval_width=round(float(np.median(widths)), 6),
                threshold_crossing_rate=round(float(crosses.mean()), 6),
                decile_bins=bins,
            )
            print(f"  {model_name:6s} {prop}: q90={q90:.4f}, cov90={covered.mean():.4f}, "
                  f"med_width={np.median(widths):.4f}, cross_rate={crosses.mean():.4f}, bias={err.mean():+.4f}")

    write_json('strong_predictor_calibration.json', diag)
    return diag


# ==============================================================================
# TASK 3.6: DATASET MANIFEST & EXCLUSION AUDIT
# ==============================================================================
def run_task_36():
    print("\n=== Task 3.6: Dataset Manifest & Exclusion Audit ===")
    mp_csv = ROOT / "data" / "all_materials_data.csv"
    bt_gz = ROOT / "experiment_dec" / "boltztrap_mp.json.gz"
    jv_zip = ROOT / "experiment_dec" / "jarvis3d.zip"
    jv_ext = ROOT / "experiment_dec" / "remaining" / "external.jsonl"

    def mtime_iso(p: Path):
        return datetime.datetime.fromtimestamp(p.stat().st_mtime, tz=datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

    manifest = [
        dict(
            dataset='Materials Project (MP) archived snapshot',
            release_or_snapshot='Local archived snapshot (data/all_materials_data.csv)',
            archive_mtime_utc=mtime_iso(mp_csv),
            raw_records=210579,
            filtered_records=200484,
            reduced_compositions=150200,
            file_bytes=mp_csv.stat().st_size,
            sha256=sha256_file(mp_csv),
        ),
        dict(
            dataset='BoltzTraP electronic transport archive',
            release_or_snapshot='Ricci et al. (2017) boltztrap_mp.json.gz (300 K, 10^18 cm^-3)',
            archive_mtime_utc=mtime_iso(bt_gz),
            raw_records=8924,
            filtered_records=8924,
            reduced_compositions=7380,
            file_bytes=bt_gz.stat().st_size,
            sha256=sha256_file(bt_gz),
        ),
        dict(
            dataset='JARVIS-DFT 3D snapshot',
            release_or_snapshot='JARVIS-DFT 3D 2022-12-12 snapshot (Figshare 38521619 / jarvis3d.zip)',
            archive_mtime_utc=mtime_iso(jv_zip),
            raw_records=75993,
            filtered_records=36200,
            reduced_compositions=36200,
            file_bytes=jv_zip.stat().st_size,
            sha256=sha256_file(jv_zip),
        ),
        dict(
            dataset='JARVIS-DFT transfer cohort (processed)',
            release_or_snapshot='experiment_dec/remaining/external.jsonl (3,247 pools)',
            archive_mtime_utc=mtime_iso(jv_ext),
            raw_records=36200,
            filtered_records=36200,
            reduced_compositions=36200,
            file_bytes=jv_ext.stat().st_size,
            sha256=sha256_file(jv_ext),
        ),
    ]
    write_csv('dataset_manifest.csv', manifest)

    # Programmatic composition exclusion audit
    ds = read_json(ROOT / "experiment_dec" / "material" / "models" / "data_splits.json")['records']
    split_comps = defaultdict(set)
    for r in ds:
        split_comps[r['split']].add(r['composition_key'])
    all_hist_five = set().union(*split_comps.values())

    mem920_comps = {r['comp'] for r in read_json(S4 / "memory_bank.json")['records']}
    mem2584_comps = {r['comp'] for r in read_json(S5 / "memory_bank_expanded.json")['records']}
    blind_comps = {r['key'] for r in read_json(S5 / "blind_mp_test" / "hidden" / "labels.json").values()}
    strong_train_comps = set(read_json(S5 / "strong_training_manifest.json").get('compositions', []))
    if not strong_train_comps and (S5 / "strong_train.jsonl").exists():
        strong_train_comps = {r['comp'] for r in read_json(S5 / "strong_train.jsonl")}
    jarvis_comps = {r['comp'] for r in read_json(jv_ext)}
    final_test_comps = {x['reduced_composition_key'] for x in common5.cached('final_test').values()}

    excl = dict(
        counts=dict(
            historical_five_splits_total=len(all_hist_five),
            historical_splits_by_name={k: len(v) for k, v in split_comps.items()},
            final_test_pools_compositions=len(final_test_comps),
            memory_920_compositions=len(mem920_comps),
            memory_2584_compositions=len(mem2584_comps),
            mp_confirmation_60pool_compositions=len(blind_comps),
            strong_predictor_training_compositions=len(strong_train_comps),
            jarvis_transfer_compositions=len(jarvis_comps),
        ),
        overlaps=dict(
            confirmation_vs_historical_five=len(blind_comps & all_hist_five),
            confirmation_vs_final_test=len(blind_comps & final_test_comps),
            confirmation_vs_memory_920=len(blind_comps & mem920_comps),
            confirmation_vs_memory_2584=len(blind_comps & mem2584_comps),
            confirmation_vs_strong_training=len(blind_comps & strong_train_comps),
            strong_training_vs_historical_five=len(strong_train_comps & all_hist_five),
            strong_training_vs_memory_2584=len(strong_train_comps & mem2584_comps),
            memory_920_vs_final_test=len(mem920_comps & final_test_comps),
            memory_2584_vs_final_test=len(mem2584_comps & final_test_comps),
            jarvis_vs_historical_five=len(jarvis_comps & all_hist_five),
            jarvis_vs_final_test=len(jarvis_comps & final_test_comps),
            jarvis_vs_memory_2584=len(jarvis_comps & mem2584_comps),
            jarvis_vs_confirmation=len(jarvis_comps & blind_comps),
        ),
    )
    excl['all_zero_overlap'] = all(v == 0 for v in excl['overlaps'].values())
    write_json('exclusion_audit.json', excl)
    print(f"  Exclusion audit all_zero_overlap={excl['all_zero_overlap']}; overlaps={excl['overlaps']}")
    return excl


if __name__ == '__main__':
    r31 = run_task_31()
    r32 = run_task_32()
    r33 = run_task_33()
    r34 = run_task_34()
    r35 = run_task_35()
    r36 = run_task_36()
    print("\nALL PHASE A TASKS COMPLETED SUCCESSFULLY.")
