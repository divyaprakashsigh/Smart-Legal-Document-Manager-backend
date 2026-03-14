from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class VersionCreate(BaseModel):
    """Schema for creating a new document version"""
    content: str = Field(..., min_length=1, description="New document content")
    created_by: str = Field(..., min_length=1, max_length=100, description="User creating this version")
    change_summary: Optional[str] = Field(None, max_length=500, description="Summary of changes")


class VersionResponse(BaseModel):
    """Schema for version response"""
    id: int
    document_id: int
    version_number: int
    created_at: datetime
    created_by: str
    change_summary: Optional[str] = None
    is_significant: bool

    class Config:
        from_attributes = True


class DiffLine(BaseModel):
    """Represents a single line in a diff"""
    type: str = Field(..., description="'added', 'removed', 'unchanged', or 'modified'")
    old_content: Optional[str] = None
    new_content: Optional[str] = None
    line_number: Optional[int] = None


class DiffResponse(BaseModel):
    """Schema for diff comparison response"""
    document_id: int
    from_version: int
    to_version: int
    from_created_at: datetime
    to_created_at: datetime
    from_created_by: str
    to_created_by: str
    differences: List[DiffLine]
    summary: str = Field(..., description="Human-readable summary of changes")
    content_similarity_percentage: float = Field(..., description="0-100, higher means more similar")

    class Config:
        from_attributes = True
