

import time
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Callable
import inspect
from src.observability.metrics import WorkflowMetrics

_runs: dict[str, dict[str, Any]] = {}


_metrics = WorkflowMetrics()

def start_run(
    run_id: str,
    workflow_id: str,
    operation: str,
) -> None:

    _runs[run_id] = {
        "run_id": run_id,
        "workflow_id": workflow_id,
        "operation": operation,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "status": "running",
        "nodes": [],
        "tokens": 0,
        "cost": 0.0,
        "revisions": 0,
    }

    _metrics.total_runs += 1


def record_node(
    run_id: str,
    node: str,
    duration_ms: float,
    status: str = "success",
    error: str | None = None,
) -> None:

    if run_id not in _runs:
        return

    event = {
        "node": node,
        "duration_ms": round(duration_ms, 2),
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    if error:
        event["error"] = error

    _runs[run_id]["nodes"].append(event)


def finish_run(run_id: str, status: str = "success") -> None:
    if run_id not in _runs:
        return

    run = _runs[run_id]

    run["status"] = status
    run["finished_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    if status == "success":
        _metrics.successful_runs += 1

    elif status == "error":
        _metrics.failed_runs += 1

    _metrics.total_tokens += run.get("tokens", 0)
    _metrics.total_cost += run.get("cost", 0.0)
    _metrics.total_revisions += run.get("revisions", 0)


def get_run(run_id: str):
    return _runs.get(run_id)


def get_all_runs():
    return list(_runs.values())


def observe_node(node_name: str, node_function: Callable):
    """
    Wrap a LangGraph node and record execution time/status.
    """

    @wraps(node_function)
    def wrapper(state, *args, **kwargs):

        run_id = state.get("run_id")

        if not run_id:
            return node_function(state, *args, **kwargs)

        start = time.perf_counter()

        try:
            result = node_function(
                state,
                *args,
                **kwargs,
            )

            duration_ms = (
                time.perf_counter() - start
            ) * 1000

            record_node(
                run_id=run_id,
                node=node_name,
                duration_ms=duration_ms,
                status="success",
            )

            return result

        except Exception as exc:

            duration_ms = (
                time.perf_counter() - start
            ) * 1000

            record_node(
                run_id=run_id,
                node=node_name,
                duration_ms=duration_ms,
                status="error",
                error=str(exc),
            )

            raise

    return wrapper

def get_metrics():
    return {
        "total_runs": _metrics.total_runs,
        "successful_runs": _metrics.successful_runs,
        "failed_runs": _metrics.failed_runs,
        "success_rate": _metrics.success_rate,
        "total_revisions": _metrics.total_revisions,
        "average_revisions": _metrics.average_revisions,
        "total_tokens": _metrics.total_tokens,
        "total_cost": _metrics.total_cost,
    }