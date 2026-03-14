"""
Notification service for handling background notifications.
"""

import logging
import os
import smtplib
from typing import Optional
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service for sending notifications about document changes.
    
    Supports:
    - Email notifications (via SMTP)
    - Logging (default)
    - Extensible for Slack, PagerDuty, etc.
    """

    # Email configuration from environment
    ENABLE_EMAIL = os.getenv("ENABLE_EMAIL_NOTIFICATIONS", "False") == "True"
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    FROM_NAME = os.getenv("SMTP_FROM_NAME", "Legal Document Manager")
    NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL", "")

    @staticmethod
    def send_email(recipient: str, subject: str, body: str) -> bool:
        """
        Send email notification via SMTP.
        
        Args:
            recipient: Email address to send to
            subject: Email subject
            body: Email body content
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not NotificationService.ENABLE_EMAIL:
            logger.info("Email notifications disabled in .env (ENABLE_EMAIL_NOTIFICATIONS=False)")
            return False

        if not NotificationService.SMTP_USERNAME or not NotificationService.SMTP_PASSWORD:
            logger.error("SMTP credentials not configured in .env")
            return False

        try:
            # Create message
            msg = MIMEMultipart()
            msg["From"] = f"{NotificationService.FROM_NAME} <{NotificationService.SMTP_USERNAME}>"
            msg["To"] = recipient
            msg["Subject"] = subject

            # Add body
            msg.attach(MIMEText(body, "html"))

            # Connect and send
            logger.info(f"Connecting to SMTP server: {NotificationService.SMTP_SERVER}:{NotificationService.SMTP_PORT}")
            server = smtplib.SMTP(NotificationService.SMTP_SERVER, NotificationService.SMTP_PORT)
            server.starttls()
            server.login(NotificationService.SMTP_USERNAME, NotificationService.SMTP_PASSWORD)
            
            server.send_message(msg)
            server.quit()

            logger.info(f"✉️ Email sent successfully to {recipient}")
            return True

        except smtplib.SMTPAuthenticationError:
            logger.error(f"❌ SMTP Authentication failed. Check your username/password in .env")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"❌ SMTP error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Failed to send email: {str(e)}")
            return False

    @staticmethod
    def notify_significant_change(
        document_id: int,
        document_title: str,
        from_version: int,
        to_version: int,
        created_by: str,
        summary: str,
        timestamp: datetime = None,
    ) -> bool:
        """
        Send notification about significant document change.
        
        This runs asynchronously in the background.
        
        Args:
            document_id: Document ID
            document_title: Document title
            from_version: Previous version number
            to_version: New version number
            created_by: User who made the change
            summary: Change summary
            timestamp: When the change occurred
            
        Returns:
            True if notification sent successfully
        """
        if timestamp is None:
            timestamp = datetime.utcnow()

        # Console log (always shown)
        message = (
            f"📝 Legal Document Updated\n"
            f"Document: {document_title} (ID: {document_id})\n"
            f"Version: {from_version} → {to_version}\n"
            f"Modified by: {created_by}\n"
            f"Time: {timestamp.isoformat()}\n"
            f"Summary: {summary}"
        )
        logger.info(f"NOTIFICATION: {message}")

        # Email notification (if enabled)
        if NotificationService.ENABLE_EMAIL and NotificationService.NOTIFICATION_EMAIL:
            email_subject = f"[Legal Docs] {document_title} Updated (v{to_version})"
            
            email_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6;">
                    <h2 style="color: #2c3e50;">📝 Legal Document Updated</h2>
                    
                    <div style="background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p><strong>Document:</strong> {document_title}</p>
                        <p><strong>Document ID:</strong> {document_id}</p>
                        <p><strong>Version:</strong> {from_version} → <span style="color: #27ae60; font-weight: bold;">{to_version}</span></p>
                        <p><strong>Modified by:</strong> {created_by}</p>
                        <p><strong>Date & Time:</strong> {timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                    
                    <div style="background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #856404;">Changes Summary:</h3>
                        <p style="color: #856404;">{summary}</p>
                    </div>
                    
                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #bdc3c7; color: #7f8c8d; font-size: 12px;">
                        <p>This is an automated notification from the Smart Legal Document Manager.</p>
                        <p>Do not reply to this email.</p>
                    </div>
                </body>
            </html>
            """
            
            return NotificationService.send_email(
                NotificationService.NOTIFICATION_EMAIL,
                email_subject,
                email_body
            )

        return True

    @staticmethod
    def log_audit_trail(
        document_id: int,
        action: str,
        user: str,
        details: str,
        timestamp: datetime = None,
    ) -> bool:
        """
        Log action to audit trail.
        
        Args:
            document_id: Document ID
            action: Action performed (create, update, delete, etc.)
            user: User who performed action
            details: Additional details
            timestamp: When action occurred
            
        Returns:
            True if logged successfully
        """
        if timestamp is None:
            timestamp = datetime.utcnow()

        audit_log = (
            f"[AUDIT] {action.upper()} | "
            f"Doc: {document_id} | "
            f"User: {user} | "
            f"Time: {timestamp.isoformat()} | "
            f"Details: {details}"
        )

        logger.info(audit_log)
        return True
