

import time
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Callable


_runs: dict[str, dict[str, Any]] = {}


def start_run(run_id: str) -> None:
    _runs[run_id] = {
        "run_id": run_id,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "status": "running",
        "nodes": [],
    }


def record_node(
    run_id: str,
    node: str,
    duration_ms: float,
    status: str = "success",
    error: str | None = None,
) -> None:

    if run_id not in _runs:
        start_run(run_id)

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
    if run_id in _runs:
        _runs[run_id]["status"] = status
        _runs[run_id]["finished_at"] = (
            datetime.now(timezone.utc).isoformat()
        )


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