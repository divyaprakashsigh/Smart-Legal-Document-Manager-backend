"""
Diff service for comparing document versions.
"""

from typing import Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.version import DocumentVersion
from app.schemas.version import DiffResponse, DiffLine
from app.utils.diff_engine import DiffEngine


class DiffService:
    """Service for comparing document versions"""

    @staticmethod
    def compare_versions(
        db: Session,
        document_id: int,
        from_version: int,
        to_version: int,
    ) -> Optional[DiffResponse]:
        """
        Compare two versions of a document.

        Args:
            db: Database session
            document_id: Document ID
            from_version: Start version number
            to_version: End version number

        Returns:
            DiffResponse with comparison details or None if versions not found
        """
        # Fetch both versions
        version_from = (
            db.query(DocumentVersion)
            .filter(
                DocumentVersion.document_id == document_id,
                DocumentVersion.version_number == from_version,
            )
            .first()
        )

        version_to = (
            db.query(DocumentVersion)
            .filter(
                DocumentVersion.document_id == document_id,
                DocumentVersion.version_number == to_version,
            )
            .first()
        )

        if not version_from or not version_to:
            return None

        # Perform diff
        diff_lines, stats = DiffEngine.compare_versions(version_from.content, version_to.content)

        # Generate summary
        summary = DiffEngine.generate_summary(stats, version_from.content, version_to.content)

        # Calculate similarity
        similarity = DiffEngine.calculate_similarity(version_from.content, version_to.content)

        # Convert DiffLineItem objects to DiffLine schemas
        diff_response_lines = [
            DiffLine(
                type=line.type,
                old_content=line.old_content,
                new_content=line.new_content,
                line_number=line.line_number,
            )
            for line in diff_lines
        ]

        return DiffResponse(
            document_id=document_id,
            from_version=from_version,
            to_version=to_version,
            from_created_at=version_from.created_at,
            to_created_at=version_to.created_at,
            from_created_by=version_from.created_by,
            to_created_by=version_to.created_by,
            differences=diff_response_lines,
            summary=summary,
            content_similarity_percentage=similarity,
        )
