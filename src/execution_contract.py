"""Typed execution-contract reference implementation and controlled-replay evaluator.

Implements the six semantic checks described in Section 2.3 of the manuscript:
  1. Task binding (`bind_task`)
  2. Canonical property routing (`canonical_route`: CGHRV / CGHTRV / CGHMRV)
  3. Record validity and identity (`verify_records`)
  4. Row and evidence alignment (`align_rows`)
  5. Ranking and citation agreement
  6. Empty-response completion (`empty_guard`)

Scope: Verifies workflow consistency under controlled replay while holding the
public task, recorded proposal, and cached frozen property predictions fixed.
Does not certify the physical accuracy of computational database labels.
"""
import copy
from typing import Dict, List, Tuple, Any
import scorer

CANONICAL_ROUTES: Dict[str, str] = {
    "S2": "CGHRV",
    "S3": "CGHTRV",
    "S6": "CGHMRV",
}

BASE_CONTRACT: Dict[str, Any] = {
    "canonical_route": False,
    "bind_task": False,
    "verify_records": False,
    "align_rows": False,
    "empty_guard": False,
    "instructions": "",
}

FULL_CONTRACT: Dict[str, Any] = {
    "canonical_route": True,
    "bind_task": True,
    "verify_records": True,
    "align_rows": True,
    "empty_guard": True,
    "instructions": "",
}


def logged_values(task: Dict[str, Any], run_record: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Aggregate successfully logged property-tool outputs keyed by material ID."""
    values = {mid: {} for mid in task["ids"]}
    for entry in run_record["tools"]:
        if entry["tool"] in "CGHMT" and "error" not in entry:
            for mid, props in entry["result"].items():
                values[mid].update(props)
    return values


def collect_metrics(task: Dict[str, Any], answer: Dict[str, Any], run_record: Dict[str, Any], output: Dict[str, Any]) -> Dict[str, Any]:
    """Score a task output against reference tie blocks and audit evidence consistency."""
    ids = output["ids"]
    citations = output.get("citations", [])
    metrics = scorer.score(answer, ids, output["completed"])
    vals = logged_values(task, run_record)
    consistent = (
        output["completed"]
        and output.get("reason") == ("PASS" if ids else "EMPTY")
        and bool(run_record["review"])
        and ids == run_record["review"]["top"]
        and citations == [dict(id=mid, **vals[mid]) for mid in ids]
    )
    ops = [entry["tool"] for entry in run_record["tools"]]
    metrics.update(
        scene=task["scene"],
        k=task["k"],
        evidence=int(consistent),
        wrong_route=sum(op not in CANONICAL_ROUTES[task["scene"]] for op in ops),
        tool_errors=sum("error" in entry for entry in run_record["tools"]),
        format_error=int(output.get("format_error", False)),
        ids=ids,
    )
    return metrics


def apply_contract(task: Dict[str, Any], recorded_trace: Dict[str, Any], contract: Dict[str, Any], execute_fn) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Apply a typed execution contract to a recorded proposal under controlled replay."""
    if contract == BASE_CONTRACT:
        return recorded_trace["agent"], recorded_trace["output"]
    parsed = recorded_trace["parsed"]
    plan = recorded_trace["plan"]
    if contract["bind_task"]:
        parsed = {k: copy.deepcopy(task[k]) for k in ("k", "mode", "constraints")}
    if contract["canonical_route"]:
        plan = CANONICAL_ROUTES[task["scene"]]
    replayed = execute_fn(task, parsed, plan)
    output = copy.deepcopy(recorded_trace["output"])
    changed = (
        replayed["evidence"] != recorded_trace["agent"]["evidence"]
        or replayed["review"] != recorded_trace["agent"]["review"]
    )
    if replayed["review"] and (changed or contract["align_rows"] or contract["verify_records"] or contract["empty_guard"]):
        ids = replayed["review"]["top"]
        if contract["verify_records"] or contract["align_rows"] or changed:
            output = {
                "ids": ids,
                "citations": replayed["evidence"],
                "reason": "PASS" if ids else "EMPTY",
                "completed": True,
                "format_error": False,
            }
        elif contract["empty_guard"] and not ids:
            output = {
                "ids": [],
                "citations": [],
                "reason": "EMPTY",
                "completed": True,
                "format_error": False,
            }
    return replayed, output
