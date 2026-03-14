"""
Background tasks for async operations like notifications.

These tasks are designed to run asynchronously so that the API
can return responses immediately without waiting for notifications.
"""

import logging
from datetime import datetime
from sqlalchemy.orm import Session

from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


def send_significant_change_notification(
    db: Session,
    document_id: int,
    document_title: str,
    from_version: int,
    to_version: int,
    created_by: str,
    summary: str,
) -> None:
    """
    Background task to send notification about significant document change.
    
    This should be called asynchronously so it doesn't block the API response.
    
    Args:
        db: Database session
        document_id: Document ID
        document_title: Document title
        from_version: Previous version
        to_version: New version
        created_by: User who made the change
        summary: Change summary
    """
    try:
        NotificationService.notify_significant_change(
            document_id=document_id,
            document_title=document_title,
            from_version=from_version,
            to_version=to_version,
            created_by=created_by,
            summary=summary,
            timestamp=datetime.utcnow(),
        )
        logger.info(f"Notification sent for document {document_id}")
    except Exception as e:
        logger.error(f"Failed to send notification for document {document_id}: {str(e)}")


def log_audit_action(
    db: Session,
    document_id: int,
    action: str,
    user: str,
    details: str,
) -> None:
    """
    Background task to log audit trail.
    
    Args:
        db: Database session
        document_id: Document ID
        action: Action performed
        user: User who performed it
        details: Additional details
    """
    try:
        NotificationService.log_audit_trail(
            document_id=document_id,
            action=action,
            user=user,
            details=details,
            timestamp=datetime.utcnow(),
        )
    except Exception as e:
        logger.error(f"Failed to log audit for document {document_id}: {str(e)}")
