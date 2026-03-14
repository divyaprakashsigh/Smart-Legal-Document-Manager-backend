from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DocumentCreate(BaseModel):
    """Schema for creating a new document with initial content"""
    title: str = Field(..., min_length=1, max_length=255, description="Document title")
    content: str = Field(..., min_length=1, description="Initial document content")
    created_by: str = Field(..., min_length=1, max_length=100, description="User creating the document")


class DocumentUpdate(BaseModel):
    """Schema for updating document metadata (title only, without creating new version)"""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="New document title")


class VersionResponse(BaseModel):
    """Schema for document version response"""
    id: int
    document_id: int
    version_number: int
    created_at: datetime
    created_by: str
    change_summary: Optional[str] = None
    is_significant: bool

    class Config:
        from_attributes = True


class DocumentResponse(BaseModel):
    """Schema for complete document response with versions"""
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    created_by: str
    versions: List[VersionResponse] = []

    class Config:
        from_attributes = True
