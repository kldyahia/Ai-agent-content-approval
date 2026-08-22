from typing import TypedDict

from src.schemas import (
    Content,
    ContentVersion,
    ReviewDecision,
    StyleViolation,
)
from src.retrieval.schemas import RetrievalPayload

class ApprovalState(TypedDict, total=False):

    run_id: str
    brief: str

    content_type: str
    current_content: Content | None

    retrieved_context: RetrievalPayload
    style_violations: list[StyleViolation]

    reviewer_decision: ReviewDecision | None
    reviewer_feedback: list[str]

    revision_count: int
    version_history: list[ContentVersion]

    current_version: int
    published_path: str | None