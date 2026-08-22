from uuid import uuid4

from fastapi import APIRouter, HTTPException
from langgraph.types import Command

from api.llm import create_llms
from api.schemas import (
    DraftRequest,
    DraftResponse,
    ReviseRequest,
    ReviseResponse,
)
from src.agent.graph import build_graph
from src.observability.tracing import (
    start_run,
    finish_run,
    get_all_runs,
    get_run,
)


from src.retrieval.retrieve import KBRetriever
router = APIRouter()

retriever = KBRetriever()

# Create the LangGraph workflow once.
# The SQLite checkpointer allows workflow state
# to persist between /draft and /revise requests.
def create_workflow():
    drafter_llm, critic_llm, reviser_llm = create_llms()

    return build_graph(
        drafter_llm=drafter_llm,
        critic_llm=critic_llm,
        reviser_llm=reviser_llm,
    )


graph = create_workflow()
@router.get("/observability/runs")
def list_observability_runs():
    return get_all_runs()


@router.get("/observability/runs/{run_id}")
def get_observability_run(run_id: str):

    run = get_run(run_id)

    if run is None:
        raise HTTPException(
            status_code=404,
            detail="Run not found",
        )

    return run

@router.post("/draft", response_model=DraftResponse)
def create_draft(request: DraftRequest):

    workflow_id = str(uuid4())
    run_id = str(uuid4())

    try:
        rag_payload = retriever.retrieve(
            brief_text=request.brief,
            content_type=request.content_type,
            k_rules=4,
            k_examples=2,
            security_test_mode=False,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"RAG retrieval failed: {str(exc)}",
        ) from exc

    initial_state = {
    "brief": request.brief,
    "content_type": request.content_type,
    "run_id": run_id,
}

    config = {
        "configurable": {
            "thread_id": workflow_id,
        }
    }

    start_run(run_id)

    try:
        result = graph.invoke(
            initial_state,
            config,
        )

        finish_run(run_id, "success")

    except Exception as exc:
        finish_run(run_id, "error")

        raise HTTPException(
            status_code=500,
            detail=f"Workflow failed: {str(exc)}",
        ) from exc

    content = result.get("current_content")

    return DraftResponse(
        workflow_id=workflow_id,
        status=(
            content.status.value
            if content is not None
            else "unknown"
        ),
        content=(
            content.model_dump()
            if content is not None
            else None
        ),
        style_violations=[
            violation.model_dump()
            for violation in result.get(
                "style_violations",
                [],
            )
        ],
        revision_count=result.get(
            "revision_count",
            0,
        ),
        current_version=result.get(
            "current_version",
            1,
        ),
    )


@router.post("/revise", response_model=ReviseResponse)
def revise_content(request: ReviseRequest):
    """
    Resume an existing workflow with a human review decision.
    """
    run_id = str(uuid4())
    config = {
        "configurable": {
            "thread_id": request.workflow_id,
        }
    }

    resume_data = {
        "decision": request.decision,
        "feedback": request.feedback,
    }

    if request.edited_content is not None:
        resume_data["edited_content"] = (
            request.edited_content
        )

    start_run(run_id)

    try:
     result = graph.invoke(
        Command(
            resume=resume_data,
        ),
        config,
     )

     print("========== GRAPH RESULT ==========")
     print(result)
     print("========== PUBLISHED PATH ==========")
     print(result.get("published_path"))
     finish_run(run_id, "success")

    except Exception as exc:
      finish_run(run_id, "error")

      raise HTTPException(
        status_code=500,
        detail=f"Workflow continuation failed: {str(exc)}",
      ) from exc
    
    content = result.get("current_content")

    return ReviseResponse(
    workflow_id=request.workflow_id,
    status=(
        content.status.value
        if content is not None
        else "unknown"
    ),
    content=(
        content.model_dump()
        if content is not None
        else None
    ),
    style_violations=[
        violation.model_dump()
        for violation in result.get("style_violations", [])
    ],
    revision_count=result.get("revision_count", 0),
    current_version=result.get("current_version", 1),
    published_path=result.get("published_path"),
)