"""
Document service layer for business logic.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.document import Document
from app.models.version import DocumentVersion
from app.schemas.document import DocumentCreate, DocumentUpdate
from app.schemas.version import VersionCreate
from app.utils.diff_engine import DiffEngine
from app.utils.validators import SignificanceValidator


class DocumentService:
    """Service for document operations"""

    @staticmethod
    def create_document(db: Session, doc_create: DocumentCreate) -> Document:
        """
        Create a new document with initial content as version 1.

        Args:
            db: Database session
            doc_create: Document creation data

        Returns:
            Created Document object
        """
        # Create document record
        document = Document(
            title=doc_create.title,
            created_by=doc_create.created_by,
        )
        db.add(document)
        db.flush()  # Get the ID without committing

        # Create first version
        version = DocumentVersion(
            document_id=document.id,
            content=doc_create.content,
            version_number=1,
            created_by=doc_create.created_by,
            change_summary="Initial version",
            is_significant=True,
        )
        db.add(version)
        db.commit()
        db.refresh(document)

        return document

    @staticmethod
    def get_document(db: Session, document_id: int) -> Optional[Document]:
        """Get a document by ID"""
        return db.query(Document).filter(Document.id == document_id).first()

    @staticmethod
    def get_all_documents(db: Session) -> List[Document]:
        """Get all documents"""
        return db.query(Document).order_by(Document.created_at.desc()).all()

    @staticmethod
    def update_document_title(db: Session, document_id: int, update_data: DocumentUpdate) -> Optional[Document]:
        """
        Update document title (metadata only, no new version created).

        Args:
            db: Database session
            document_id: Document ID
            update_data: Update data

        Returns:
            Updated document or None if not found
        """
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return None

        if update_data.title:
            document.title = update_data.title
            document.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def create_version(db: Session, document_id: int, version_create: VersionCreate) -> Optional[DocumentVersion]:
        """
        Create a new version of a document.

        Args:
            db: Database session
            document_id: Document ID
            version_create: Version creation data

        Returns:
            Created DocumentVersion object or None if document not found
        """
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return None

        # Get the latest version to compare
        latest_version = (
            db.query(DocumentVersion)
            .filter(DocumentVersion.document_id == document_id)
            .order_by(DocumentVersion.version_number.desc())
            .first()
        )

        # Determine if this is a significant change
        is_significant = True
        if latest_version:
            is_significant = SignificanceValidator.is_significant_change(
                latest_version.content, version_create.content
            )

        # Create new version
        new_version = DocumentVersion(
            document_id=document_id,
            content=version_create.content,
            version_number=(latest_version.version_number + 1) if latest_version else 1,
            created_by=version_create.created_by,
            change_summary=version_create.change_summary,
            is_significant=is_significant,
        )

        db.add(new_version)
        document.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(new_version)

        return new_version

    @staticmethod
    def get_versions(db: Session, document_id: int) -> List[DocumentVersion]:
        """Get all versions of a document"""
        return (
            db.query(DocumentVersion)
            .filter(DocumentVersion.document_id == document_id)
            .order_by(DocumentVersion.version_number.asc())
            .all()
        )

    @staticmethod
    def get_version(db: Session, document_id: int, version_number: int) -> Optional[DocumentVersion]:
        """Get a specific version of a document"""
        return (
            db.query(DocumentVersion)
            .filter(
                DocumentVersion.document_id == document_id,
                DocumentVersion.version_number == version_number,
            )
            .first()
        )

    @staticmethod
    def delete_document(db: Session, document_id: int) -> bool:
        """
        Delete a document and all its versions.

        Args:
            db: Database session
            document_id: Document ID

        Returns:
            True if deleted, False if not found
        """
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return False

        db.delete(document)
        db.commit()
        return True

    @staticmethod
    def delete_version(db: Session, document_id: int, version_number: int) -> bool:
        """
        Delete a specific version of a document.
        Does NOT delete the entire document.

        Args:
            db: Database session
            document_id: Document ID
            version_number: Version number to delete

        Returns:
            True if deleted, False if not found
        """
        version = (
            db.query(DocumentVersion)
            .filter(
                DocumentVersion.document_id == document_id,
                DocumentVersion.version_number == version_number,
            )
            .first()
        )

        if not version:
            return False

        # Check if this is the only version
        version_count = db.query(DocumentVersion).filter(
            DocumentVersion.document_id == document_id
        ).count()

        if version_count <= 1:
            return False  # Don't allow deleting the only version

        db.delete(version)
        db.commit()
        return True
