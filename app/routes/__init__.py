"""
API Routes for document operations.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import threading

from app.db import get_db
from app.services.document_service import DocumentService
from app.services.diff_service import DiffService
from app.services.notification_service import NotificationService
from app.schemas.document import (
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
)
from app.schemas.version import VersionCreate, VersionResponse, DiffResponse
from app.tasks import send_significant_change_notification

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(
    doc_create: DocumentCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new legal document with initial content.

    - **title**: Document title
    - **content**: Initial document content
    - **created_by**: User creating the document
    """
    document = DocumentService.create_document(db, doc_create)

    # Log audit trail in background
    threading.Thread(
        target=NotificationService.log_audit_trail,
        args=(
            document.id,
            "create",
            doc_create.created_by,
            f"Document created: {doc_create.title}",
        ),
    ).start()

    return document


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Get a document by ID"""
    document = DocumentService.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document


@router.get("", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    """List all documents"""
    return DocumentService.get_all_documents(db)


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document_title(
    document_id: int,
    update_data: DocumentUpdate,
    db: Session = Depends(get_db),
):
    """
    Update document title (metadata only).

    Does NOT create a new version. Only updates the title.

    - **title**: New document title (optional)
    """
    document = DocumentService.update_document_title(db, document_id, update_data)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    # Log audit
    threading.Thread(
        target=NotificationService.log_audit_trail,
        args=(
            document_id,
            "update_title",
            update_data.title or "unknown",
            f"Title updated to: {update_data.title}",
        ),
    ).start()

    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete a document and all its versions permanently.

    This is a destructive operation - all history is deleted.
    """
    success = DocumentService.delete_document(db, document_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    # Log audit
    threading.Thread(
        target=NotificationService.log_audit_trail,
        args=(document_id, "delete", "system", "Document and all versions deleted"),
    ).start()


@router.post("/{document_id}/versions", response_model=VersionResponse, status_code=status.HTTP_201_CREATED)
def create_version(
    document_id: int,
    version_create: VersionCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new version of a document.

    - **content**: New document content
    - **created_by**: User making the change
    - **change_summary**: Brief description of changes (optional)
    """
    # Check document exists
    document = DocumentService.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    # Create new version
    version = DocumentService.create_version(db, document_id, version_create)
    if not version:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to create version")

    # If significant change, trigger background notification (non-blocking)
    if version.is_significant:
        # Get previous version for diff
        versions = DocumentService.get_versions(db, document_id)
        prev_version = versions[-2] if len(versions) > 1 else None

        if prev_version:
            diff_service = DiffService()
            diff = diff_service.compare_versions(db, document_id, prev_version.version_number, version.version_number)
            summary = diff.summary if diff else "Content changed"
        else:
            summary = version.change_summary or "Version created"

        # Run notification in background thread
        threading.Thread(
            target=send_significant_change_notification,
            args=(
                db,
                document_id,
                document.title,
                version.version_number - 1 if len(versions) > 1 else version.version_number,
                version.version_number,
                version.created_by,
                summary,
            ),
        ).start()

    return version


@router.get("/{document_id}/versions", response_model=list[VersionResponse])
def list_versions(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Get all versions of a document"""
    document = DocumentService.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    return DocumentService.get_versions(db, document_id)


@router.get("/{document_id}/versions/{version_number}", response_model=VersionResponse)
def get_version(
    document_id: int,
    version_number: int,
    db: Session = Depends(get_db),
):
    """Get a specific version of a document"""
    version = DocumentService.get_version(db, document_id, version_number)
    if not version:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Version not found")
    return version


@router.delete("/{document_id}/versions/{version_number}", status_code=status.HTTP_204_NO_CONTENT)
def delete_version(
    document_id: int,
    version_number: int,
    db: Session = Depends(get_db),
):
    """
    Delete a specific version of a document.

    Does NOT delete the document itself, only this version.
    You cannot delete the last remaining version of a document.
    """
    document = DocumentService.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    success = DocumentService.delete_version(db, document_id, version_number)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete version. Either version not found or it's the only version.",
        )

    threading.Thread(
        target=NotificationService.log_audit_trail,
        args=(document_id, "delete_version", "system", f"Version {version_number} deleted"),
    ).start()


@router.get("/{document_id}/diff", response_model=DiffResponse)
def compare_versions(
    document_id: int,
    from_version: int,
    to_version: int,
    db: Session = Depends(get_db),
):
    """
    Compare two versions of a document.

    Shows exactly what changed between two points in time.

    - **from_version**: Starting version number
    - **to_version**: Ending version number

    Returns detailed diff with:
    - Lines added
    - Lines removed
    - Lines modified
    - Similarity percentage
    """
    document = DocumentService.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    diff = DiffService.compare_versions(db, document_id, from_version, to_version)
    if not diff:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="One or both versions not found")

    return diff
