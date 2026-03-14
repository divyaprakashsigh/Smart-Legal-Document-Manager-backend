from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.ext.declarative import declarative_base as declarative_base_ext

Base = declarative_base()


class Document(Base):
    """
    Main Document entity. Represents a legal document.
    
    Attributes:
        id: Unique document identifier
        title: Document title (can be updated independently)
        created_at: When the document was first created
        updated_at: When the document was last modified (metadata change)
        created_by: User who created the document
    """
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100), nullable=False)

    # Relationship to versions
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Document(id={self.id}, title={self.title}, created_by={self.created_by})>"
