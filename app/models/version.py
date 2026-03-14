from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.models.document import Base


class DocumentVersion(Base):
    """
    Represents a version/snapshot of a document's content.
    
    Every time a user saves changes, a new version is created.
    The original content is never overwritten.
    
    Attributes:
        id: Unique version identifier
        document_id: Foreign key to the parent Document
        content: The actual text content of this version
        version_number: Sequential version number (1, 2, 3, ...)
        created_at: When this version was created
        created_by: User who created this version
        change_summary: Brief description of what changed
        is_significant: Whether this version has significant changes from previous
    """
    __tablename__ = "document_versions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    version_number = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    created_by = Column(String(100), nullable=False)
    change_summary = Column(String(500), nullable=True)
    is_significant = Column(Boolean, default=True)

    # Relationship back to document
    document = relationship("Document", back_populates="versions")

    def __repr__(self):
        return f"<DocumentVersion(doc_id={self.document_id}, version={self.version_number}, created_by={self.created_by})>"

    class Config:
        from_attributes = True
