"""Prediction-space local feasibility estimation, utility ordering, and empirical quantile gating.

Reference implementation corresponding to Section 2.4 of the manuscript:
  - Composition-excluded empirical feasibility estimation in prediction space
  - Scenario utility ordering (lexicographic, weighted midrank, Pareto)
  - Pool-level empirical quantile gate (`s = max_i p_i`) calibrated on 28-candidate null pools
  - 153-feature descriptor augmentation used by the stronger 30,000-composition HGBR predictor

Note: The empirical quantile gate follows conformal calibration motivation but is
evaluated empirically under the study's pool construction rather than treated as a
distribution-free finite-sample guarantee.
"""
import math
from collections import defaultdict
from typing import Dict, List, Tuple, Any
import numpy as np

BASE_POLICY_PARAMS: Dict[str, Any] = {
    "neighbors": 31,
    "scale_g": 1.0,
    "scale_h": 1.0,
    "scale_m": 1.0,
    "bandwidth": 1.0,
    "w0": 0.75,
    "high_conf": 0.7,
    "alpha": 0.10,
}


def validate_policy(params: Dict[str, Any]) -> Dict[str, Any]:
    """Validate experience-policy hyperparameters against the permitted search grid."""
    assert set(params) == set(BASE_POLICY_PARAMS)
    assert type(params["neighbors"]) is int and params["neighbors"] in (11, 21, 31, 51, 75)
    for k in ("scale_g", "scale_h", "scale_m", "bandwidth"):
        assert type(params[k]) in (int, float) and 0.5 <= params[k] <= 2.0
    for k in ("w0", "high_conf"):
        assert type(params[k]) in (int, float) and 0.5 <= params[k] <= 1.0
    assert params["alpha"] in (0.05, 0.10, 0.20)
    return params


def allowed_composition(task: Dict[str, Any], cand: Dict[str, Any]) -> bool:
    """Check explicit composition constraints (e.g., oxygen membership in S6)."""
    req = task["constraints"].get("required_elements", [])
    elems = set(cand.get("elements", []))
    return all(el in elems for el in req)


def hard_feasible(task: Dict[str, Any], cand: Dict[str, Any]) -> bool:
    """Evaluate hard property cutoffs for S2, S6, or S3 tasks."""
    if not allowed_composition(task, cand):
        return False
    c = task["constraints"]
    if cand["h"] > c["hull_max"]:
        return False
    if "gap_min" in c and cand["g"] < c["gap_min"]:
        return False
    if "gap_max" in c and c["gap_max"] is not None and cand["g"] > c["gap_max"]:
        return False
    car = c.get("carrier")
    if task["scene"] == "S6" and car:
        if cand["m_" + car] > c["mass_max"]:
            return False
    if task["scene"] == "S3":
        if cand["m_" + car] > c["mass_max"] or abs(cand["s_" + car]) < c["min_abs_seebeck"] or cand["pf_" + car] < c["min_pf"]:
            return False
    return True


def local_feasibility_probs(task: Dict[str, Any], pool_values: Dict[str, Dict[str, Any]], memory: List[Dict[str, Any]], params: Dict[str, Any]) -> Dict[str, float]:
    """Compute composition-excluded kernel-weighted empirical feasibility scores."""
    excluded = {v["key"] for v in pool_values.values()}
    car = task["constraints"].get("carrier")
    scene = task["scene"]
    hist = [
        r for r in memory
        if r["comp"] not in excluded and (not car or ("m_" + car in r["p"] and "m_" + car in r["y"]))
    ]
    if scene == "S3":
        hist = [r for r in hist if all(k in r["y"] for k in ("m_p", "m_n", "s_p", "s_n", "pf_p", "pf_n"))]
    if not hist:
        return {mid: 0.0 for mid in pool_values}

    def vec(v: Dict[str, Any]) -> List[float]:
        out = [v["g"] / (0.5 * params["scale_g"]), v["h"] / (0.05 * params["scale_h"])]
        if car and scene == "S6":
            out.append(math.log1p(max(0.0, v["m_" + car])) / params["scale_m"])
        return out

    X = np.array([vec(r["p"]) for r in hist], dtype=float)
    Y = np.array([hard_feasible(task, dict(r["y"], elements=r.get("elements", r["y"].get("elements", [])))) for r in hist], dtype=float)
    scores: Dict[str, float] = {}
    for mid, v in pool_values.items():
        if not allowed_composition(task, v):
            scores[mid] = 0.0
            continue
        d2 = np.sum((X - vec(v)) ** 2, axis=1)
        idx = np.argsort(d2, kind="stable")[: params["neighbors"]]
        z = -d2[idx] / (2.0 * params["bandwidth"] ** 2)
        w = np.exp(z - z.max())
        scores[mid] = float((w @ Y[idx]) / w.sum())
        if scene == "S3":
            c = task["constraints"]
            if v["m_" + car] > c["mass_max"] or abs(v["s_" + car]) < c["min_abs_seebeck"] or v["pf_" + car] < c["min_pf"]:
                scores[mid] = 0.0
    return scores


def calibrate_null_thresholds(null_scores_by_key: Dict[str, List[float]], alpha: float) -> Dict[str, float]:
    """Compute ceil((n + 1)(1 - alpha)) upper-quantile pool thresholds advanced via nextafter."""
    thresholds: Dict[str, float] = {}
    for key, vals in null_scores_by_key.items():
        n = len(vals)
        rank = math.ceil((n + 1) * (1.0 - alpha))
        q = sorted(vals)[rank - 1] if rank <= n else 1.0
        thresholds[key] = float(np.nextafter(q, np.inf))
    return thresholds


def augment_153_features(X: np.ndarray) -> np.ndarray:
    """Construct the 153-dimensional feature vector from the 138 base ASE descriptors."""
    from ase.data import covalent_radii

    frac = X[:, :118]
    z = np.arange(1, 119)
    entropy = -np.sum(frac * np.log(np.maximum(frac, 1e-30)), axis=1)
    extra = [
        entropy,
        np.sum(frac > 0, axis=1),
        np.sum(frac ** 2, axis=1),
        frac @ (z ** 2),
        frac @ (z ** 3),
        frac @ (np.nan_to_num(np.asarray(covalent_radii[1:119])) ** 2),
    ]
    extra += [np.sum(frac[:, a:b], axis=1) for a, b in [(20, 30), (38, 48), (71, 80), (56, 71)]]
    extra += [
        X[:, 131] * X[:, 132],
        X[:, 133] / np.maximum(X[:, 136], 1e-6),
        X[:, 137] / np.maximum(X[:, 132], 1e-6),
        X[:, 118] * X[:, 131],
        X[:, 119] * X[:, 133],
    ]
    return np.column_stack([X] + extra)
