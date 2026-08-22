from typing import Any, Literal

from pydantic import BaseModel, Field


class DraftRequest(BaseModel):
    brief: str = Field(..., min_length=1)
    content_type: str = Field(..., min_length=1)


class DraftResponse(BaseModel):
    workflow_id: str
    status: str
    content: dict[str, Any] | None = None
    style_violations: list[dict[str, Any]] = Field(
        default_factory=list
    )
    revision_count: int = 0
    current_version: int = 1
    published_path: str | None = None
    


class ReviseRequest(BaseModel):
    workflow_id: str = Field(..., min_length=1)
    decision: Literal["approve", "reject", "edit"]
    feedback: list[str] = Field(
        default_factory=list
    )
    edited_content: dict[str, Any] | None = None


class ReviseResponse(BaseModel):
    workflow_id: str
    status: str
    content: dict[str, Any] | None = None
    style_violations: list[dict[str, Any]] = Field(
        default_factory=list
    )
    revision_count: int = 0
    current_version: int = 1
    published_path: str | None = None


class WorkflowStatusResponse(BaseModel):
    workflow_id: str
    status: str
    content: dict[str, Any] | None = None
    style_violations: list[dict[str, Any]] = Field(
        default_factory=list
    )
    reviewer_feedback: list[str] = Field(
        default_factory=list
    )
    revision_count: int = 0
    current_version: int = 1