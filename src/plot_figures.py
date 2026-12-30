"""Render all 7 formal publication figures for Manuscript v3 (vector PDF + 300 dpi PNG)."""
import sys
sys.dont_write_bytecode = True
import os
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_k] = '1'

import csv
import json
import math
import warnings
from pathlib import Path
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from ase.io import read as ase_read
from ase.data import covalent_radii, atomic_numbers
from ase.data.colors import jmol_colors

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "data"
RES = REPO / "results"
OUT = REPO / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Unified journal palette per specification
C = {
    'fixed': '#7F7F7F',
    'static': '#1F77B4',
    'contract': '#2CA02C',
    'v1': '#FF7F0E',
    'v2': '#D62728',
    'strong_hard': '#9467BD',
    'strong_risk': '#8C564B',
    'raw': '#BDBDBD',
    'heur': '#1F77B4',
    'frozen': '#08306B',
    'knn': '#2CA02C',
    'navy': '#1B365D',
    'slate': '#4A5568',
    'light_blue': '#EBF4FF',
    'light_orange': '#FFF4E6',
    'light_green': '#ECFDF5',
    'light_gray': '#F7FAFC',
    'border_gray': '#CBD5E0',
}

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'DejaVu Sans', 'Helvetica'],
    'font.size': 9.0,
    'axes.titlesize': 10.0,
    'axes.titleweight': 'bold',
    'axes.labelsize': 9.0,
    'xtick.labelsize': 8.2,
    'ytick.labelsize': 8.2,
    'legend.fontsize': 8.0,
    'pdf.fonttype': 42,
    'svg.fonttype': 'none',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})


def save_fig(fig, stem):
    png = OUT / f"{stem}.png"
    pdf = OUT / f"{stem}.pdf"
    fig.savefig(png, dpi=300, bbox_inches='tight', pad_inches=0.12, facecolor='white')
    fig.savefig(pdf, bbox_inches='tight', pad_inches=0.12, facecolor='white')
    plt.close(fig)
    print(f"Saved {stem}.png ({png.stat().st_size:,} B) and .pdf ({pdf.stat().st_size:,} B)")


def rbox(ax, x, y, w, h, text, fc='#FFFFFF', ec='#334155', lw=1.2, fs=8.3, fw='normal', tc='#1E293B', ls='-', pad=0.02, va='center', ha='center'):
    box = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad={pad},rounding_size=0.08",
                         facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=2)
    ax.add_patch(box)
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha=ha, va=va, fontsize=fs, fontweight=fw, color=tc, zorder=3)
    return box


def arrow(ax, x1, y1, x2, y2, color='#334155', lw=1.2, ls='-', rad=0.0):
    arr = FancyArrowPatch((x1, y1), (x2, y2),
                          connectionstyle=f"arc3,rad={rad}",
                          arrowstyle='-|>,head_length=5,head_width=3',
                          color=color, linewidth=lw, linestyle=ls, zorder=4)
    ax.add_patch(arr)


def read_csv_list(p: Path):
    with p.open('r', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def read_json(p: Path):
    return json.loads(p.read_text(encoding='utf-8-sig'))


# ==============================================================================
# FIGURE 1: Screening workflow and execution contract (schematic)
# ==============================================================================
def make_fig1():
    fig, ax = plt.subplots(figsize=(12.2, 6.4))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.4)
    ax.axis('off')

    # Header note
    ax.text(0.15, 6.18, "Schematic: Screening workflow, typed execution contract, and decision policy",
            fontsize=10.5, fontweight='bold', color=C['navy'])

    # Dashed Controlled Replay outer container (top row)
    replay_box = FancyBboxPatch((0.12, 2.92), 11.96, 3.05, boxstyle="round,pad=0.04,rounding_size=0.12",
                                facecolor='#F8FAFC', edgecolor='#64748B', linewidth=1.3, linestyle='--', zorder=1)
    ax.add_patch(replay_box)
    ax.text(0.28, 5.79, "Controlled replay scope (fixed task, recorded proposal, and cached property values; contract varied)",
            fontsize=8.1, fontweight='bold', color='#334155')
    ax.text(11.95, 5.44, "Conditional recovery on recorded proposals, not deployed autonomy",
            fontsize=7.6, style='italic', color='#64748B', ha='right')

    # Top row: Execution Path
    ax.text(0.28, 5.42, "(a) Execution verification path", fontsize=9.0, fontweight='bold', color=C['static'])
    rbox(ax, 0.28, 4.15, 1.45, 1.05, "Public task\n+\nRecorded\nproposal", fc=C['light_blue'], ec=C['static'], fs=8.0, fw='bold')
    rbox(ax, 2.02, 4.15, 1.38, 1.05, "Task parser &\nparameter\nbinding", fc='#FFFFFF', ec=C['static'], fs=8.0)

    # Typed execution contract enclosure with 6 check boxes
    rbox(ax, 3.70, 3.12, 3.35, 2.30, "", fc='#EFF6FF', ec=C['static'], lw=1.5)
    ax.text(5.375, 5.23, "Typed Execution Contract (6 semantic checks)", ha='center', va='center',
            fontsize=8.3, fontweight='bold', color=C['navy'], zorder=3)
    checks = [
        ("1. Task binding", 3.84, 4.55), ("2. Canonical route", 5.44, 4.55),
        ("3. Record identity", 3.84, 3.92), ("4. Row/evidence align", 5.44, 3.92),
        ("5. Rank/cite agree", 3.84, 3.29), ("6. Empty completion", 5.44, 3.29),
    ]
    for label, cx, cy in checks:
        rbox(ax, cx, cy, 1.48, 0.48, label, fc='#FFFFFF', ec='#3B82F6', lw=0.9, fs=7.5)

    # Property route branches
    rbox(ax, 7.36, 4.22, 2.15, 1.15, "Canonical property routes\nS2: C-G-H-R-V\nS3: C-G-H-T-R-V\nS6: C-G-H-M-R-V",
         fc='#FFFFFF', ec=C['static'], fs=7.7)
    rbox(ax, 7.36, 3.12, 2.15, 0.88, "Frozen predictors / lookup\n(cached values unchanged;\nnot retrained)",
         fc='#F1F5F9', ec='#64748B', fs=7.5)

    # Candidate records & verified ranking
    rbox(ax, 9.82, 4.15, 2.08, 1.05, "Verified candidate\nrecords, ranking,\n& aligned evidence",
         fc=C['light_green'], ec=C['contract'], lw=1.3, fs=8.0, fw='bold')
    ax.text(10.86, 3.55, "C: comp.  G: gap  H: hull\nM: hole mass  T: transport\nR: rank  V: verify",
            ha='center', va='center', fontsize=7.2, color='#475569')

    arrow(ax, 1.75, 4.67, 2.00, 4.67, C['static'])
    arrow(ax, 3.42, 4.67, 3.68, 4.67, C['static'])
    arrow(ax, 7.07, 4.78, 7.34, 4.78, C['static'])
    arrow(ax, 8.43, 4.20, 8.43, 4.02, '#475569')
    arrow(ax, 8.43, 4.02, 8.43, 4.20, '#475569')
    arrow(ax, 9.53, 4.67, 9.80, 4.67, C['contract'])

    # Bottom row: Decision Path
    dec_box = FancyBboxPatch((0.12, 0.62), 11.96, 2.06, boxstyle="round,pad=0.04,rounding_size=0.12",
                             facecolor='#FFFBF5', edgecolor='#F59E0B', linewidth=1.2, zorder=1)
    ax.add_patch(dec_box)
    ax.text(0.28, 2.48, "(b) Experience-guided decision and abstention path  (frozen property predictions unchanged)",
            fontsize=9.0, fontweight='bold', color='#B45309')

    rbox(ax, 0.28, 0.90, 1.55, 1.25, "Query pool\n(24–64 or 28\ncandidates)", fc='#FFFFFF', ec=C['v1'], fs=8.0)
    rbox(ax, 2.13, 0.90, 2.10, 1.25, "Composition-excluded\nexperience memory\nv1: 920 compositions\nv2: 2,584 compositions", fc=C['light_orange'], ec=C['v1'], fs=7.7)
    rbox(ax, 4.53, 0.90, 1.90, 1.25, "Local empirical\nfeasibility p_i\n(prediction-space\ndistances)", fc='#FFFFFF', ec=C['v1'], fs=7.8)
    rbox(ax, 6.73, 0.90, 1.65, 1.25, "Utility-aware\ncandidate\nordering\n(budget K)", fc='#FFFFFF', ec=C['contract'], fs=7.8)
    rbox(ax, 8.68, 0.90, 1.60, 1.25, "Optional abstention\nv1: original rule\nv2: quantile gate\n(s = max_i p_i)", fc='#FEF2F2', ec=C['v2'], fs=7.7)
    rbox(ax, 10.58, 1.62, 1.32, 0.56, "Ranked Top-K", fc=C['light_green'], ec=C['contract'], fs=7.8, fw='bold')
    rbox(ax, 10.58, 0.88, 1.32, 0.56, "Abstain (empty)", fc='#FEF2F2', ec=C['v2'], fs=7.8, fw='bold')

    arrow(ax, 1.85, 1.52, 2.11, 1.52, C['v1'])
    arrow(ax, 4.25, 1.52, 4.51, 1.52, C['v1'])
    arrow(ax, 6.45, 1.52, 6.71, 1.52, C['v1'])
    arrow(ax, 8.40, 1.52, 8.66, 1.52, C['v2'])
    arrow(ax, 10.30, 1.72, 10.56, 1.90, C['contract'])
    arrow(ax, 10.30, 1.32, 10.56, 1.16, C['v2'])

    # Scope footer
    ax.text(6.10, 0.25,
            "Scope boundaries: Execution contract verifies workflow consistency, not physical accuracy of database labels. "
            "Matched kNN / kernel baselines are evaluated separately as rank-only comparators (no abstention gate).",
            ha='center', va='center', fontsize=7.8, style='italic', color='#475569')

    save_fig(fig, "fig1_workflow_contract")


# ==============================================================================
# FIGURE 2: Dataset partitioning and evaluation design
# ==============================================================================
def make_fig2():
    fig, ax = plt.subplots(figsize=(12.2, 6.0))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.0)
    ax.axis('off')

    ax.text(0.15, 5.76, "Dataset partitioning, composition isolation, and evaluation architecture",
            fontsize=10.5, fontweight='bold', color=C['navy'])

    # Left: MP retrospective
    rbox(ax, 0.15, 2.20, 3.65, 3.35, "", fc='#F8FAFC', ec=C['static'], lw=1.3)
    ax.text(1.975, 5.36, "(a) Materials Project (MP) retrospective", ha='center', va='center',
            fontsize=8.8, fontweight='bold', color=C['static'])
    rbox(ax, 0.35, 4.62, 3.25, 0.54, "210,579 raw MP records\n-> filter: 200,484 records / 150,200 comp. groups",
         fc='#FFFFFF', ec=C['static'], fs=7.6)
    rbox(ax, 0.35, 3.92, 3.25, 0.50, "Composition key = reduced stoichiometry\n(all polymorphs kept in same split)",
         fc=C['light_blue'], ec=C['static'], fs=7.5)
    rbox(ax, 0.35, 3.16, 3.25, 0.56, "Five historical partitions\nTrain (65%) | Val (10%) | Cal (10%)\nFit / Select / Dev | Final test (7.5%)",
         fc='#FFFFFF', ec='#475569', fs=7.4)
    rbox(ax, 0.35, 2.38, 3.25, 0.58, "Retrospective benchmark\n52 independent pools | 156 tasks\nS2 (34) | S6 (9) | S3 (9)",
         fc=C['light_orange'], ec=C['v1'], fs=7.6, fw='bold')
    arrow(ax, 1.975, 4.60, 1.975, 4.44, C['static'])
    arrow(ax, 1.975, 3.90, 1.975, 3.74, C['static'])
    arrow(ax, 1.975, 3.14, 1.975, 2.98, C['v1'])

    # Middle: Archive-unseen MP confirmation
    rbox(ax, 4.18, 2.20, 3.85, 3.35, "", fc='#F8FAFC', ec=C['contract'], lw=1.3)
    ax.text(6.105, 5.36, "(b) Archive-unseen MP confirmation", ha='center', va='center',
            fontsize=8.8, fontweight='bold', color=C['contract'])
    rbox(ax, 4.38, 4.46, 3.45, 0.70, "60 independent pools | 180 tasks\n1,680 distinct compositions (28 / pool)\nS2: 30 pools  |  S6 (gap/hull): 30 pools",
         fc=C['light_green'], ec=C['contract'], fs=7.7, fw='bold')
    rbox(ax, 4.38, 3.68, 3.45, 0.58, "50% natural / 50% guaranteed-feasible\n21 empty-reference tasks (20 S2, 1 S6)",
         fc='#FFFFFF', ec=C['contract'], fs=7.5)
    rbox(ax, 4.38, 2.92, 3.45, 0.58, "Zero composition overlap verified:\nvs 5 partitions (0) | memory (0) | 30k train (0)",
         fc='#FFFFFF', ec='#16A34A', ls='--', fs=7.4)
    ax.text(6.105, 2.48, "Same database; archive-unseen\n(not historically blind)", ha='center', va='center',
            fontsize=7.5, style='italic', color='#B45309')
    arrow(ax, 3.82, 4.82, 4.36, 4.82, C['contract'], ls='--')

    # Right: JARVIS external transfer
    rbox(ax, 8.40, 2.20, 3.65, 3.35, "", fc='#F8FAFC', ec=C['strong_hard'], lw=1.3)
    ax.text(10.225, 5.36, "(c) JARVIS external transfer", ha='center', va='center',
            fontsize=8.8, fontweight='bold', color=C['strong_hard'])
    rbox(ax, 8.60, 4.46, 3.25, 0.70, "JARVIS-DFT 3D (2022-12-12)\n75,993 raw -> 36,200 compositions\n3,247 pools (2,556 narrow | 691 wide)",
         fc='#F5F3FF', ec=C['strong_hard'], fs=7.5, fw='bold')
    rbox(ax, 8.60, 3.68, 3.25, 0.58, "Gap / hull screening only\nZero overlap vs MP splits & memory (0)",
         fc='#FFFFFF', ec=C['strong_hard'], ls='--', fs=7.5)
    rbox(ax, 8.60, 2.92, 3.25, 0.58, "Fixed candidate budgets: K = 1, K = 3\nRank-only, frozen-gate, & kNN comparators",
         fc='#FFFFFF', ec='#64748B', fs=7.5)
    ax.text(10.225, 2.48, "Previously scored external archive\n(not historically blind)", ha='center', va='center',
            fontsize=7.5, style='italic', color='#B45309')

    # Bottom left: BoltzTraP
    rbox(ax, 0.15, 0.98, 4.60, 0.95,
         "(d) BoltzTraP transport archive (300 K, 10^18 cm^-3)\n8,924 native records / 7,380 reduced-composition groups\nUsed strictly as S3 transport lookup (not independently validated predictor)",
         fc='#FFFBEB', ec='#D97706', lw=1.1, fs=7.5)

    # Bottom right: Evaluation design
    rbox(ax, 5.00, 0.98, 7.05, 0.95,
         "(e) Statistical evaluation & freeze protocol\nPool = independent unit; tasks, ranking modes, and K evaluated within pool.\n2,000 pool-paired bootstrap resamples (seed 42) conditional on 5 frozen policies; per-seed exact McNemar.\nAll 13 cross-split composition overlap checks = 0 (all_zero_overlap = True).",
         fc='#F1F5F9', ec=C['navy'], lw=1.1, fs=7.5)

    arrow(ax, 1.975, 1.95, 1.975, 2.18, '#D97706', ls='--')
    ax.text(6.10, 0.35,
            "All polymorphs sharing a reduced stoichiometry remain in a single split. "
            "Seeds share evaluation pools and are not treated as independent benchmark replicates.",
            ha='center', va='center', fontsize=7.8, style='italic', color='#475569')

    save_fig(fig, "fig2_dataset_partitioning")


# ==============================================================================
# FIGURE 3: Execution recovery and retrospective policy comparison
# ==============================================================================
def make_fig3():
    fig = plt.figure(figsize=(12.2, 7.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.15], width_ratios=[1.0, 1.25], hspace=0.38, wspace=0.32)

    # (a) Fixed agent vs Static execution diagnostics
    ax_a = fig.add_subplot(gs[0, 0])
    cats = ['F1', 'Evidence\nconsistency', 'Execution\nfailure']
    fixed_v = [0.1432, 0.7628, 0.1026]
    static_v = [0.2246, 0.9872, 0.0128]
    x = np.arange(len(cats))
    w = 0.34
    b1 = ax_a.bar(x - w / 2, fixed_v, w, label='Fixed agent', color=C['fixed'], edgecolor='#333333', lw=0.6)
    b2 = ax_a.bar(x + w / 2, static_v, w, label='Static workflow', color=C['static'], edgecolor='#333333', lw=0.6)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax_a.text(bar.get_x() + bar.get_width() / 2, h + 0.02, f"{h:.4f}", ha='center', va='bottom', fontsize=7.6)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(cats)
    ax_a.set_ylim(0, 1.14)
    ax_a.set_ylabel("Score / Rate")
    ax_a.set_title("(a) Execution diagnostics (52 pools, 156 tasks)", loc='left')
    ax_a.legend(frameon=False, loc='upper right')
    ax_a.grid(axis='y', linestyle=':', alpha=0.5)

    # (b) 9 retrospective policies F1 horizontal bars sorted by F1
    ax_b = fig.add_subplot(gs[:, 1])
    policies = [
        ('Memory w/o contract', 0.1078, '#A0AEC0'),
        ('Failure-driven search', 0.1308, '#94A3B8'),
        ('Fixed agent', 0.1432, C['fixed']),
        ('Generic search', 0.1493, '#CBD5E1'),
        ('Prompt-only', 0.2216, '#60A5FA'),
        ('Static workflow', 0.2246, C['static']),
        ('Complete v1 policy', 0.2371, C['v1']),
        ('Contract-only policy', 0.2427, C['contract']),
        ('Contract + exp., no abstention', 0.2830, '#FDBA74'),
    ]
    labels = [p[0] for p in policies]
    vals = [p[1] for p in policies]
    cols = [p[2] for p in policies]
    y = np.arange(len(policies))
    bars = ax_b.barh(y, vals, height=0.62, color=cols, edgecolor='#333333', lw=0.6)
    for bar, v in zip(bars, vals):
        ax_b.text(v + 0.005, bar.get_y() + bar.get_height() / 2, f"{v:.4f}", va='center', ha='left', fontsize=8.0)
    ax_b.axvline(0.1432, color=C['fixed'], linestyle='--', lw=0.9, alpha=0.8)
    ax_b.set_yticks(y)
    ax_b.set_yticklabels(labels)
    ax_b.set_xlim(0, 0.345)
    ax_b.set_xlabel("Pool-mean Top-K F1")
    ax_b.set_title("(b) Retrospective 52-pool policy comparison", loc='left')
    ax_b.grid(axis='x', linestyle=':', alpha=0.5)

    # (c) Pairwise F1 differences forest plot
    ax_c = fig.add_subplot(gs[1, 0])
    cs_ci = read_json(RES / "contract_vs_static_ci.json")['all']['f1']
    contrasts = [
        ('v1 − Fixed agent', 0.0940, 0.0294, 0.1583, C['v1']),
        ('Contract-only − Static', cs_ci['difference'], cs_ci['ci_lo'], cs_ci['ci_hi'], C['contract']),
        ('v1 − Prompt-only', 0.0155, -0.0399, 0.0695, '#64748B'),
        ('v1 − Static workflow', 0.0126, -0.0420, 0.0670, C['static']),
        ('v1 − Contract-only', -0.0056, -0.0588, 0.0491, '#64748B'),
    ]
    yc = np.arange(len(contrasts))[::-1]
    ax_c.axvline(0.0, color='#333333', linestyle='--', lw=1.0)
    for yi, (lbl, d, lo, hi, col) in zip(yc, contrasts):
        ax_c.errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt='o', color=col, ecolor=col,
                      elinewidth=1.6, capsize=3.5, markersize=5.5)
        ax_c.text(hi + 0.006, yi, f"{d:+.4f} [{lo:+.4f}, {hi:+.4f}]", va='center', ha='left', fontsize=7.3)
    ax_c.set_yticks(yc)
    ax_c.set_yticklabels([c[0] for c in contrasts])
    ax_c.set_xlim(-0.085, 0.305)
    ax_c.set_xlabel("Paired F1 difference (95% bootstrap CI)")
    ax_c.set_title("(c) Pool-paired F1 contrasts (2,000 resamples)", loc='left')
    ax_c.grid(axis='x', linestyle=':', alpha=0.5)

    save_fig(fig, "fig3_execution_retrospective")


# ==============================================================================
# FIGURE 4: MP confirmation and risk-coverage results
# ==============================================================================
def make_fig4():
    rc_rows = read_csv_list(RES / "risk_coverage_summary.csv")
    sweep_rows = read_csv_list(RES / "risk_coverage_sweep.csv")

    def get_rc(pol, met):
        for r in rc_rows:
            if r['record'] == 'metric' and r['policy'] == pol and r['scene'] == 'all' and r['metric'] == met:
                return float(r['estimate']), float(r['ci_lo']), float(r['ci_hi']), int(r['n_pools'])
        raise KeyError((pol, met))

    fig = plt.figure(figsize=(12.6, 8.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], hspace=0.38, wspace=0.28)

    p_specs = [
        ('base_hard_cutoff', 'Base hard-cutoff', C['static'], 'o'),
        ('complete_v1', 'Complete v1', C['v1'], 's'),
        ('quantile_gated_v2', 'Quantile-gated v2', C['v2'], '^'),
        ('strong_hard_cutoff', 'Strong hard-cutoff', C['strong_hard'], 'D'),
        ('strong_risk', 'Strong risk policy', C['strong_risk'], 'v'),
    ]

    # (a) F1 vs empty-pool rejection scatter
    ax_a = fig.add_subplot(gs[0, 0])
    offsets = {
        'base_hard_cutoff': (-0.015, -0.025, 'right'),
        'complete_v1': (0.018, 0.020, 'left'),
        'quantile_gated_v2': (-0.004, 0.054, 'right'),
        'strong_hard_cutoff': (0.018, 0.014, 'left'),
        'strong_risk': (-0.020, -0.024, 'right'),
    }
    for key, lbl, col, mk in p_specs:
        f1, _, _, _ = get_rc(key, 'overall_f1')
        rej, _, _, _ = get_rc(key, 'empty_pool_rejection')
        ax_a.scatter(rej, f1, color=col, marker=mk, s=75, edgecolor='#222222', lw=0.7, zorder=4)
        dx, dy, ha = offsets[key]
        ax_a.text(rej + dx, f1 + dy, f"{lbl}\n({f1:.3f}, {rej:.2f})", fontsize=7.4, ha=ha, va='center', color=col, fontweight='bold')
    # Trade-off arrows (slightly curved away from labels)
    ax_a.annotate('', xy=(0.968, 0.153), xytext=(0.672, 0.246),
                  arrowprops=dict(arrowstyle='->', color=C['v2'], lw=1.1, ls='--', connectionstyle='arc3,rad=-0.06'))
    ax_a.annotate('', xy=(0.988, 0.118), xytext=(0.545, 0.285),
                  arrowprops=dict(arrowstyle='->', color=C['strong_risk'], lw=1.1, ls='--', connectionstyle='arc3,rad=0.06'))
    ax_a.set_xlim(0.45, 1.07)
    ax_a.set_ylim(0.05, 0.355)
    ax_a.set_xlabel("Empty-pool rejection rate (n = 15 empty pools)")
    ax_a.set_ylabel("Overall Top-K F1 (n = 60 pools)")
    ax_a.set_title("(a) Retrieval F1 vs empty-pool rejection", loc='left')
    ax_a.grid(True, linestyle=':', alpha=0.5)

    # (b) Risk-coverage operating curves (empirical threshold sweep + 5 policy points)
    ax_b = fig.add_subplot(gs[0, 1])
    for sw_name, lbl, col in [('v2_base_sweep', 'v2 base sweep (tau=0..0.7)', C['v2']),
                              ('v2_strong_sweep', 'Strong risk sweep (tau=0..0.7)', C['strong_risk'])]:
        pts = [r for r in sweep_rows if r['method'] == sw_name and r['accepted_only_f1'] != '']
        covs = [float(r['coverage']) for r in pts]
        fr = [float(r['false_rejection_rate']) for r in pts]
        ax_b.plot(covs, fr, '-o', color=col, lw=1.3, markersize=3.8, alpha=0.75, label=lbl)
    for key, lbl, col, mk in p_specs:
        cov, _, _, _ = get_rc(key, 'coverage')
        fr, _, _, _ = get_rc(key, 'false_rejection_rate')
        ax_b.scatter(cov, fr, color=col, marker=mk, s=80, edgecolor='#111111', lw=0.8, zorder=5, label=lbl)
    ax_b.set_xlim(0.0, 1.05)
    ax_b.set_ylim(-0.02, 1.02)
    ax_b.set_xlabel("Coverage (fraction returning >= 1 candidate)")
    ax_b.set_ylabel("False-rejection rate (feasible pools rejected)")
    ax_b.set_title("(b) Empirical risk–coverage operating points", loc='left')
    ax_b.legend(frameon=False, fontsize=7.0, loc='upper right', ncol=1)
    ax_b.grid(True, linestyle=':', alpha=0.5)

    # (c) Grouped bars: Coverage, False-rejection, Empty-pool rejection, Accepted-only F1
    ax_c = fig.add_subplot(gs[1, :])
    metrics_c = [
        ('coverage', 'Coverage', '#3B82F6'),
        ('false_rejection_rate', 'False-rejection rate', '#EF4444'),
        ('empty_pool_rejection', 'Empty-pool rejection', '#10B981'),
        ('accepted_only_f1', 'Accepted-only F1', '#F59E0B'),
    ]
    x = np.arange(len(p_specs))
    w = 0.19
    for mi, (mkey, mlbl, mcol) in enumerate(metrics_c):
        vals, lo_e, hi_e = [], [], []
        for pkey, _, _, _ in p_specs:
            est, lo, hi, _ = get_rc(pkey, mkey)
            vals.append(est)
            lo_e.append(max(0.0, est - lo))
            hi_e.append(max(0.0, hi - est))
        pos = x + (mi - 1.5) * w
        bars = ax_c.bar(pos, vals, w, yerr=[lo_e, hi_e], capsize=2.5, label=mlbl,
                        color=mcol, edgecolor='#333333', lw=0.5, error_kw=dict(lw=0.9, ecolor='#222222'))
        for bar, v, he in zip(bars, vals, hi_e):
            ax_c.text(bar.get_x() + bar.get_width() / 2, v + he + 0.018, f"{v:.3f}",
                      ha='center', va='bottom', fontsize=6.9)
    ax_c.set_xticks(x)
    ax_c.set_xticklabels([p[1] for p in p_specs])
    ax_c.set_ylim(0, 1.18)
    ax_c.set_ylabel("Pool-mean rate / F1 (95% bootstrap CI)")
    ax_c.set_title("(c) MP confirmation risk–coverage decomposition (60 pools, 180 tasks)", loc='left')
    ax_c.legend(frameon=False, ncol=4, loc='upper center')
    ax_c.grid(axis='y', linestyle=':', alpha=0.5)

    save_fig(fig, "fig4_mp_risk_coverage")


# ==============================================================================
# FIGURE 5: Predictor accuracy and ranking outcomes
# ==============================================================================
def make_fig5():
    preds = read_json(DATA / "mp_confirmation" / "blind_predictions.json")
    labels = read_json(DATA / "mp_confirmation" / "hidden" / "labels.json")
    sm = read_json(DATA / "mp_confirmation" / "stage5_strong_predictor_metrics.json")

    mids = sorted(labels.keys())
    g_true = np.array([labels[m]['g'] for m in mids])
    h_true = np.array([labels[m]['h'] for m in mids])
    g_base = np.array([preds['base'][m]['g'] for m in mids])
    h_base = np.array([preds['base'][m]['h'] for m in mids])
    g_str = np.array([preds['strong'][m]['g'] for m in mids])
    h_str = np.array([preds['strong'][m]['h'] for m in mids])

    fig = plt.figure(figsize=(12.2, 8.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 0.9], hspace=0.36, wspace=0.28)

    # (a) Band gap predicted vs reference
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.scatter(g_true, g_base, s=8, alpha=0.25, color=C['static'], label='Base (MAE 0.808, RMSE 1.110 eV)')
    ax_a.scatter(g_true, g_str, s=8, alpha=0.28, color=C['strong_hard'], label='Strong 30k (MAE 0.604, RMSE 0.925 eV)')
    lim_g = max(g_true.max(), g_base.max(), g_str.max()) + 0.3
    ax_a.plot([0, lim_g], [0, lim_g], 'k--', lw=1.0)
    ax_a.set_xlim(-0.2, lim_g)
    ax_a.set_ylim(-0.2, lim_g)
    ax_a.set_xlabel("Reference band gap (eV)")
    ax_a.set_ylabel("Predicted band gap (eV)")
    ax_a.set_title("(a) Band gap (n = 1,680 confirmation compositions)", loc='left')
    ax_a.legend(frameon=True, facecolor='white', framealpha=0.85, fontsize=7.5, loc='upper left')
    ax_a.grid(True, linestyle=':', alpha=0.5)

    # (b) Hull energy predicted vs reference
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.scatter(h_true, h_base, s=8, alpha=0.25, color=C['static'], label='Base (MAE 0.102, RMSE 0.192 eV/atom)')
    ax_b.scatter(h_true, h_str, s=8, alpha=0.28, color=C['strong_hard'], label='Strong 30k (MAE 0.072, RMSE 0.140 eV/atom)')
    lim_h = min(2.5, max(h_true.max(), h_base.max(), h_str.max()) + 0.1)
    ax_b.plot([0, lim_h], [0, lim_h], 'k--', lw=1.0)
    ax_b.set_xlim(-0.05, lim_h)
    ax_b.set_ylim(-0.05, lim_h)
    ax_b.set_xlabel("Reference hull energy (eV/atom)")
    ax_b.set_ylabel("Predicted hull energy (eV/atom)")
    ax_b.set_title("(b) Energy above hull (n = 1,680; view <= 2.5 eV/atom)", loc='left')
    ax_b.legend(frameon=True, facecolor='white', framealpha=0.85, fontsize=7.5, loc='upper left')
    ax_b.grid(True, linestyle=':', alpha=0.5)

    # (c) Paired MAE differences (strong - base)
    ax_c = fig.add_subplot(gs[1, 0])
    dg = sm['paired_pool_bootstrap_mae_difference']['g']
    dh = sm['paired_pool_bootstrap_mae_difference']['h']
    items_c = [
        ('Band gap MAE\n(eV)', dg['difference'], dg['lo'], dg['hi'], C['strong_hard']),
        ('Hull energy MAE\n(eV/atom)', dh['difference'], dh['lo'], dh['hi'], C['static']),
    ]
    yc = [1, 0]
    ax_c.axvline(0.0, color='#333333', linestyle='--', lw=1.0)
    for yi, (lbl, d, lo, hi, col) in zip(yc, items_c):
        ax_c.errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt='o', color=col, ecolor=col, elinewidth=1.8, capsize=4, markersize=6)
        tx = d if yi == 1 else min(d, -0.075)
        ax_c.text(tx, yi + 0.22, f"{d:.4f} [{lo:.4f}, {hi:.4f}]", ha='center', va='bottom', fontsize=7.8, fontweight='bold', color=col)
    ax_c.set_yticks(yc)
    ax_c.set_yticklabels([i[0] for i in items_c])
    ax_c.set_ylim(-0.55, 1.65)
    ax_c.set_xlim(-0.27, 0.03)
    ax_c.set_xlabel("Paired MAE difference: Strong − Base (95% CI)")
    ax_c.set_title("(c) Pool-paired MAE reduction (60 pools)", loc='left')
    ax_c.grid(axis='x', linestyle=':', alpha=0.5)

    # (d) Joint-constraint FNR & Decision outcome contrast
    ax_d = fig.add_subplot(gs[1, 1])
    cats_d = ['Joint-constraint\nFNR (n=505)', 'Hard-cutoff\nOverall F1', 'Risk-gated\nOverall F1']
    base_d = [0.6772, 0.1859, 0.1462]
    str_d = [0.5406, 0.2948, 0.1084]
    xd = np.arange(len(cats_d))
    wd = 0.34
    b1 = ax_d.bar(xd - wd / 2, base_d, wd, label='Base predictor', color=C['static'], edgecolor='#333333', lw=0.6)
    b2 = ax_d.bar(xd + wd / 2, str_d, wd, label='Strong 30k predictor', color=C['strong_hard'], edgecolor='#333333', lw=0.6)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax_d.text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.4f}", ha='center', va='bottom', fontsize=7.6)
    ax_d.set_xticks(xd)
    ax_d.set_xticklabels(cats_d)
    ax_d.set_ylim(0, 0.82)
    ax_d.set_ylabel("Rate / F1")
    ax_d.set_title("(d) Lower MAE does not guarantee better gated decisions", loc='left')
    ax_d.legend(frameon=False, loc='upper right')
    ax_d.grid(axis='y', linestyle=':', alpha=0.5)

    save_fig(fig, "fig5_predictor_accuracy")


# ==============================================================================
# FIGURE 6: JARVIS transfer and budget dependence (with matched kNN comparator)
# ==============================================================================
def make_fig6():
    loc = read_json(RES / "baseline_local_summary.json")['jarvis_transfer']['mem920_v1matched']
    knn_k1 = loc['knn_prob_then_util']['K1_all']
    knn_k3 = loc['knn_prob_then_util']['K3_all']

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(12.8, 4.9), gridspec_kw={'width_ratios': [1.05, 1.15], 'wspace': 0.56})

    # (a) Grouped bars at K=1 and K=3
    groups = ['K = 1', 'K = 3']
    x = np.arange(2)
    w = 0.19
    series = [
        ('Raw hard ranking', [0.1746, 0.2618], C['raw']),
        ('Frozen-gate heuristic', [0.1542, 0.2654], C['frozen']),
        ('Experience heuristic (rank-only)', [0.1727, 0.3038], C['heur']),
        ('Standard kNN (k=31, 920-comp)', [knn_k1['hit_pool_rate'], knn_k3['hit_pool_rate']], C['knn']),
    ]
    for idx, (lbl, vals, col) in enumerate(series):
        pos = x + (idx - 1.5) * w
        bars = ax_a.bar(pos, vals, w, label=lbl, color=col, edgecolor='#333333', lw=0.6)
        for bar, v in zip(bars, vals):
            ax_a.text(bar.get_x() + bar.get_width() / 2, v + 0.008, f"{v:.4f}", ha='center', va='bottom', fontsize=7.4)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(groups)
    ax_a.set_ylim(0, 0.42)
    ax_a.set_ylabel("Feasible hit-pool rate (3,247 pools)")
    ax_a.set_title("(a) JARVIS hit-pool rate by budget (36,200 compositions)", loc='left')
    ax_a.legend(frameon=False, loc='upper left', fontsize=7.6)
    ax_a.grid(axis='y', linestyle=':', alpha=0.5)

    # (b) Paired difference vs Raw hard ranking forest plot
    contrasts = [
        ('Standard kNN (K=3)', knn_k3['diff_vs_raw'], knn_k3['diff_vs_raw_lo'], knn_k3['diff_vs_raw_hi'], C['knn']),
        ('Experience rank-only (K=3)', 0.0420, 0.0326, 0.0511, C['heur']),
        ('Frozen-gate heuristic (K=3)', 0.0036, -0.0052, 0.0120, C['frozen']),
        ('Standard kNN (K=1)', knn_k1['diff_vs_raw'], knn_k1['diff_vs_raw_lo'], knn_k1['diff_vs_raw_hi'], C['knn']),
        ('Experience rank-only (K=1)', -0.0019, -0.0099, 0.0061, C['heur']),
        ('Frozen-gate heuristic (K=1)', -0.0205, -0.0285, -0.0127, C['frozen']),
    ]
    yc = np.arange(len(contrasts))[::-1]
    ax_b.axvline(0.0, color='#333333', linestyle='--', lw=1.0)
    for yi, (lbl, d, lo, hi, col) in zip(yc, contrasts):
        ax_b.errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt='o', color=col, ecolor=col,
                      elinewidth=1.7, capsize=3.5, markersize=5.5)
        ax_b.text(hi + 0.003, yi, f"{d:+.4f} [{lo:+.4f}, {hi:+.4f}]", va='center', ha='left', fontsize=7.4)
    ax_b.set_yticks(yc)
    ax_b.set_yticklabels([c[0] for c in contrasts])
    ax_b.set_xlim(-0.042, 0.165)
    ax_b.set_xlabel("Paired hit-pool rate difference vs raw hard ranking (95% CI)")
    ax_b.set_title("(b) Paired differences vs raw hard ranking", loc='left')
    ax_b.grid(axis='x', linestyle=':', alpha=0.5)

    save_fig(fig, "fig6_jarvis_transfer")


# ==============================================================================
# FIGURE 7: Structure-linked screening errors (REAL CIF 3D renderings + bars)
# ==============================================================================
def draw_cif_3d(ax, cif_path: Path):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        atoms = ase_read(str(cif_path))
    cell = atoms.get_cell().array  # (3, 3)
    pos = atoms.get_positions()
    nums = atoms.get_atomic_numbers()
    syms = atoms.get_chemical_symbols()

    # Draw unit cell wireframe
    origin = np.zeros(3)
    a, b, c = cell[0], cell[1], cell[2]
    corners = np.array([origin, a, b, c, a + b, a + c, b + c, a + b + c])
    edges_idx = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (2, 4), (2, 6), (3, 5), (3, 6), (4, 7), (5, 7), (6, 7)]
    segs = [[corners[i], corners[j]] for i, j in edges_idx]
    ax.add_collection3d(Line3DCollection(segs, colors='#475569', linewidths=0.8, linestyles='--', alpha=0.75))

    # Draw bonds using covalent radii cutoff (within cell)
    bond_segs = []
    n_at = len(atoms)
    for i in range(n_at):
        ri = covalent_radii[nums[i]]
        for j in range(i + 1, n_at):
            rj = covalent_radii[nums[j]]
            d = np.linalg.norm(pos[i] - pos[j])
            if 0.4 < d <= 1.22 * (ri + rj):
                bond_segs.append([pos[i], pos[j]])
    if bond_segs:
        ax.add_collection3d(Line3DCollection(bond_segs, colors='#94A3B8', linewidths=1.3, alpha=0.85))

    # Draw atoms by element with JMOL colors
    unique_syms = sorted(set(syms), key=lambda s: atomic_numbers[s])
    handles = []
    for sym in unique_syms:
        z = atomic_numbers[sym]
        mask = [s == sym for s in syms]
        col = tuple(jmol_colors[z])
        # Slightly darken very light colors (like white/pale gray) for white background readability
        if sum(col) > 2.5:
            col = (0.65, 0.65, 0.70)
        sz = max(45, min(190, (covalent_radii[z] ** 2) * 85))
        ax.scatter(pos[mask, 0], pos[mask, 1], pos[mask, 2], s=sz, color=[col], edgecolor='#1E293B', linewidth=0.6, depthshade=True, alpha=0.95)
        handles.append(Line2D([0], [0], marker='o', color='w', markerfacecolor=col, markeredgecolor='#1E293B', markersize=6.5, label=sym))

    # Equal aspect framing
    all_pts = np.vstack([corners, pos])
    center = all_pts.mean(axis=0)
    span = np.max(all_pts.max(axis=0) - all_pts.min(axis=0)) * 0.56
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.view_init(elev=18, azim=35)
    ax.set_axis_off()
    ax.legend(handles=handles, loc='lower left', frameon=True, facecolor='white', framealpha=0.85, fontsize=7.4, ncol=len(handles), handletextpad=0.2, columnspacing=0.6)


def make_fig7():
    cif_dir = DATA / "structure_cases_cifs"
    cases = [
        dict(
            panel='(a)', mid='mp-641', formula=r'As$_2$S$_3$', sg=r'$P2_1/c$ (No. 14)',
            mode='Stability-boundary miss',
            bars=[('Hull energy (eV/atom)', 0.113503, 0.000061, 0.05, 'max')],
        ),
        dict(
            panel='(b)', mid='mp-1212011', formula=r'InSbSe$_3$', sg=r'$Pnma$ (No. 62)',
            mode='Band-gap-boundary miss',
            bars=[('Band gap (eV)', 0.652658, 1.102000, 1.00, 'min')],
        ),
        dict(
            panel='(c)', mid='mp-11709', formula=r'B$_3$O$_6$Sm', sg=r'$C2/c$ (No. 15)',
            mode='Hole-mass-boundary miss',
            bars=[(r'Hole mass ($m_e$)', 15.035426, 3.060000, 12.0, 'max')],
        ),
        dict(
            panel='(d)', mid='mp-1104265', formula=r'K$_3$TmV$_2$O$_8$', sg=r'$P\bar{3}m1$ (No. 164)',
            mode='Combined gap & hull miss',
            bars=[('Band gap (eV)', 2.595442, 3.416900, 3.0, 'min'),
                  ('Hull (eV/atom)', 0.067003, 0.000000, 0.05, 'max')],
        ),
    ]

    fig = plt.figure(figsize=(12.2, 9.6))
    outer = fig.add_gridspec(2, 2, hspace=0.34, wspace=0.22)

    for idx, c in enumerate(cases):
        r, col = divmod(idx, 2)
        sub = outer[r, col].subgridspec(2, 1, height_ratios=[2.25, 1.05], hspace=0.10)
        ax3d = fig.add_subplot(sub[0], projection='3d')
        draw_cif_3d(ax3d, cif_dir / f"{c['mid']}.cif")
        ax3d.set_title(f"{c['panel']} {c['formula']} ({c['mid']}, {c['sg']})\n{c['mode']}",
                       fontsize=9.2, fontweight='bold', color=C['navy'], pad=2)

        axb = fig.add_subplot(sub[1])
        nb = len(c['bars'])
        if nb == 1:
            prop_lbl, pred_v, ref_v, cut_v, kind = c['bars'][0]
            y_pos = [1, 0]
            axb.barh(y_pos, [pred_v, ref_v], height=0.52, color=[C['v2'], C['contract']], edgecolor='#333333', lw=0.6)
            axb.axvline(cut_v, color=C['navy'], linestyle='--', lw=1.4, label=f'Cutoff = {cut_v}')
            xmax = max(pred_v, ref_v, cut_v) * 1.28
            axb.text(pred_v + xmax * 0.02, 1, f"{pred_v:.4f}", va='center', fontsize=7.6)
            axb.text(ref_v + xmax * 0.02, 0, f"{ref_v:.4f}", va='center', fontsize=7.6)
            axb.set_yticks(y_pos)
            axb.set_yticklabels(['Predicted', 'Reference'])
            axb.set_xlim(0, xmax)
            axb.set_xlabel(prop_lbl, fontsize=8.0)
            axb.legend(frameon=False, loc='lower right' if pred_v > ref_v else 'upper right', fontsize=7.3)
            axb.grid(axis='x', linestyle=':', alpha=0.5)
        else:
            # Two normalized ratio bars (value / cutoff) so gap and hull display clearly side by side
            labels_2 = ['Band gap\n(cutoff ≥ 3.0 eV)', 'Hull energy\n(cutoff ≤ 0.05)']
            pred_ratios = [c['bars'][0][1] / c['bars'][0][3], c['bars'][1][1] / c['bars'][1][3]]
            ref_ratios = [c['bars'][0][2] / c['bars'][0][3], c['bars'][1][2] / c['bars'][1][3]]
            y2 = np.arange(2)[::-1]
            h2 = 0.34
            axb.barh(y2 + h2 / 2, pred_ratios, h2, color=C['v2'], edgecolor='#333333', lw=0.6, label='Predicted')
            axb.barh(y2 - h2 / 2, ref_ratios, h2, color=C['contract'], edgecolor='#333333', lw=0.6, label='Reference')
            axb.axvline(1.0, color=C['navy'], linestyle='--', lw=1.4, label='Cutoff (ratio = 1.0)')
            axb.text(pred_ratios[0] - 0.03, y2[0] + h2 / 2, f"{c['bars'][0][1]:.3f} eV", va='center', ha='right', fontsize=7.0, color='white', fontweight='bold')
            axb.text(ref_ratios[0] + 0.03, y2[0] - h2 / 2, f"{c['bars'][0][2]:.3f} eV", va='center', ha='left', fontsize=7.1)
            axb.text(pred_ratios[1] + 0.03, y2[1] + h2 / 2, f"{c['bars'][1][1]:.4f} eV/at.", va='center', ha='left', fontsize=7.1)
            axb.text(ref_ratios[1] + 0.03, y2[1] - h2 / 2, f"{c['bars'][1][2]:.4f} eV/at.", va='center', ha='left', fontsize=7.1)
            axb.set_yticks(y2)
            axb.set_yticklabels(labels_2, fontsize=7.5)
            axb.set_xlim(0, 2.05)
            axb.set_xlabel("Ratio to task threshold (dashed line = 1.0)", fontsize=7.8)
            axb.legend(frameon=False, loc='lower center', bbox_to_anchor=(0.5, 1.00), fontsize=6.9, ncol=3)
            axb.grid(axis='x', linestyle=':', alpha=0.5)

    fig.text(0.5, 0.01,
             "Post-evaluation, computational-reference attribution rendered directly from archived MP CIF coordinates "
             "(spglib symprec = 0.01 Å). No orbital mechanism or experimental validation is claimed.",
             ha='center', fontsize=7.9, style='italic', color='#475569')

    save_fig(fig, "fig7_structure_cases")


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    make_fig7()
    print("\nALL 7 V3 FIGURES RENDERED SUCCESSFULLY.")
