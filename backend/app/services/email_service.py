import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List, Optional, Any
from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """
    Reusable email dispatch service supporting SMTP delivery and development/test mode.
    Never logs credentials, auth tokens, passwords, or resume text.
    """

    def __init__(self):
        # In-memory log of dispatched emails for test inspection and development debugging
        self.sent_emails_log: List[Dict[str, Any]] = []

    def clear_sent_emails(self) -> None:
        """Clear test email log."""
        self.sent_emails_log.clear()

    def get_sent_emails(self) -> List[Dict[str, Any]]:
        """Return dispatched emails captured in memory."""
        return list(self.sent_emails_log)

    def render_template(
        self,
        template_name: str,
        context: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate subject, plain text, and styled HTML email bodies for notification events.
        """
        user_name = context.get("user_name", "Valued User")
        portal_name = "CareerPulse"

        if template_name == "application_submitted":
            posting_title = context.get("posting_title", "the position")
            company_name = context.get("company_name", "the employer")
            subject = f"Application Submitted: {posting_title} at {company_name}"
            text_body = (
                f"Hello {user_name},\n\n"
                f"Your application for '{posting_title}' at {company_name} has been submitted successfully.\n"
                f"You can monitor your application status anytime on your CareerPulse dashboard.\n\n"
                f"Best regards,\nThe {portal_name} Team"
            )
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                <div style="background: linear-gradient(135deg, #4f46e5, #7c3aed); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 24px;">Application Submitted</h1>
                </div>
                <div style="padding: 24px 8px; line-height: 1.6;">
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>Your application for <strong>{posting_title}</strong> at <strong>{company_name}</strong> was submitted successfully.</p>
                    <div style="background-color: #f8fafc; border-left: 4px solid #4f46e5; padding: 16px; margin: 20px 0; border-radius: 4px;">
                        <p style="margin: 0; font-weight: 600;">Position: {posting_title}</p>
                        <p style="margin: 4px 0 0; color: #64748b;">Company: {company_name}</p>
                    </div>
                    <p>The hiring team has received your application and will review your profile shortly.</p>
                </div>
                <div style="border-top: 1px solid #e2e8f0; padding-top: 16px; font-size: 12px; color: #94a3b8; text-align: center;">
                    <p>&copy; {portal_name} Job &amp; Internship Portal. All rights reserved.</p>
                </div>
            </div>
            """

        elif template_name == "application_status_changed":
            posting_title = context.get("posting_title", "your application")
            company_name = context.get("company_name", "the employer")
            new_status = context.get("new_status", "UPDATED")
            comment = context.get("comment")
            subject = f"Status Update: {posting_title} ({new_status})"
            
            comment_text = f"\nNote from reviewer: {comment}\n" if comment else ""
            comment_html = (
                f'<div style="background: #f1f5f9; padding: 12px; border-radius: 6px; margin: 12px 0;">'
                f'<p style="margin: 0; font-style: italic; color: #334155;">&ldquo;{comment}&rdquo;</p>'
                f'</div>'
            ) if comment else ""

            text_body = (
                f"Hello {user_name},\n\n"
                f"The status of your application for '{posting_title}' at {company_name} has been updated to: {new_status}.\n"
                f"{comment_text}\n"
                f"Log in to CareerPulse to view additional timeline details.\n\n"
                f"Best regards,\nThe {portal_name} Team"
            )
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                <div style="background: linear-gradient(135deg, #0284c7, #0369a1); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 24px;">Application Status Update</h1>
                </div>
                <div style="padding: 24px 8px; line-height: 1.6;">
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>Your application status has been updated for <strong>{posting_title}</strong> at <strong>{company_name}</strong>.</p>
                    <div style="background-color: #f0f9ff; border: 1px solid #bae6fd; padding: 16px; margin: 20px 0; border-radius: 8px; text-align: center;">
                        <span style="font-size: 13px; text-transform: uppercase; letter-spacing: 0.05em; color: #0284c7; font-weight: bold;">New Status</span>
                        <h2 style="margin: 8px 0 0; color: #0369a1; font-size: 20px;">{new_status}</h2>
                    </div>
                    {comment_html}
                    <p>Check your candidate application tracking dashboard for full audit history.</p>
                </div>
                <div style="border-top: 1px solid #e2e8f0; padding-top: 16px; font-size: 12px; color: #94a3b8; text-align: center;">
                    <p>&copy; {portal_name} Job &amp; Internship Portal.</p>
                </div>
            </div>
            """

        elif template_name == "new_application_received":
            posting_title = context.get("posting_title", "your posting")
            candidate_name = context.get("candidate_name", "A candidate")
            subject = f"New Application: {candidate_name} applied for {posting_title}"
            text_body = (
                f"Hello {user_name},\n\n"
                f"A new application has been submitted by {candidate_name} for '{posting_title}'.\n"
                f"Log in to your recruiter portal to review their profile and resume.\n\n"
                f"Best regards,\nThe {portal_name} Team"
            )
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                <div style="background: linear-gradient(135deg, #10b981, #059669); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 24px;">New Application Received</h1>
                </div>
                <div style="padding: 24px 8px; line-height: 1.6;">
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p><strong>{candidate_name}</strong> has just applied for your posting: <strong>{posting_title}</strong>.</p>
                    <p>You can review their profile, cover letter, and attached resume in your recruitment pipeline dashboard.</p>
                </div>
                <div style="border-top: 1px solid #e2e8f0; padding-top: 16px; font-size: 12px; color: #94a3b8; text-align: center;">
                    <p>&copy; {portal_name} Job &amp; Internship Portal.</p>
                </div>
            </div>
            """

        elif template_name == "application_withdrawn":
            posting_title = context.get("posting_title", "the position")
            company_name = context.get("company_name", "the employer")
            is_recruiter = context.get("is_recruiter", False)
            candidate_name = context.get("candidate_name", user_name)

            if is_recruiter:
                subject = f"Application Withdrawn: {candidate_name} - {posting_title}"
                text_body = (
                    f"Hello {user_name},\n\n"
                    f"{candidate_name} has withdrawn their application for '{posting_title}'.\n\n"
                    f"Best regards,\nThe {portal_name} Team"
                )
                html_body = f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                    <div style="background: linear-gradient(135deg, #f59e0b, #d97706); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                        <h1 style="margin: 0; font-size: 24px;">Application Withdrawn</h1>
                    </div>
                    <div style="padding: 24px 8px; line-height: 1.6;">
                        <p>Hello <strong>{user_name}</strong>,</p>
                        <p>Candidate <strong>{candidate_name}</strong> has withdrawn their application for <strong>{posting_title}</strong>.</p>
                    </div>
                </div>
                """
            else:
                subject = f"Application Withdrawn Confirmation: {posting_title}"
                text_body = (
                    f"Hello {user_name},\n\n"
                    f"This confirms that you have withdrawn your application for '{posting_title}' at {company_name}.\n\n"
                    f"Best regards,\nThe {portal_name} Team"
                )
                html_body = f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                    <div style="background: linear-gradient(135deg, #64748b, #475569); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                        <h1 style="margin: 0; font-size: 24px;">Withdrawal Confirmed</h1>
                    </div>
                    <div style="padding: 24px 8px; line-height: 1.6;">
                        <p>Hello <strong>{user_name}</strong>,</p>
                        <p>You have successfully withdrawn your application for <strong>{posting_title}</strong> at <strong>{company_name}</strong>.</p>
                    </div>
                </div>
                """

        elif template_name == "security_alert":
            alert_message = context.get("alert_message", "A security-sensitive event occurred on your account.")
            subject = f"Security Alert: {portal_name} Account"
            text_body = (
                f"Hello {user_name},\n\n"
                f"Security Notice:\n{alert_message}\n\n"
                f"If you did not perform this action, please contact support immediately.\n\n"
                f"Best regards,\nThe {portal_name} Security Team"
            )
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                <div style="background: linear-gradient(135deg, #e11d48, #be123c); padding: 24px; border-radius: 12px; text-align: center; color: white;">
                    <h1 style="margin: 0; font-size: 24px;">Security Notice</h1>
                </div>
                <div style="padding: 24px 8px; line-height: 1.6;">
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>{alert_message}</p>
                    <p style="color: #64748b; font-size: 13px;">If you did not authorize this action, please contact support.</p>
                </div>
            </div>
            """

        else:
            subject = context.get("subject", f"Notification from {portal_name}")
            message = context.get("message", "")
            text_body = f"Hello {user_name},\n\n{message}\n\nBest regards,\nThe {portal_name} Team"
            html_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #1e293b;">
                <p>Hello <strong>{user_name}</strong>,</p>
                <p>{message}</p>
            </div>
            """

        return {
            "subject": subject,
            "text_body": text_body,
            "html_body": html_body,
        }

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        text_body: str,
        html_body: Optional[str] = None,
        event_type: str = "GENERIC"
    ) -> bool:
        """
        Dispatches an email via SMTP if EMAIL_ENABLED=true.
        In development/test mode, captures safe metadata in sent_emails_log without external connections.
        Never raises exceptions to callers; logs warnings safely.
        """
        if not recipient_email or "@" not in recipient_email:
            logger.warning("EmailService: Skipped dispatch to invalid recipient address.")
            return False

        # Safe record for testing and logging (mask recipient email partially if desired, or record safely)
        record = {
            "recipient_email": recipient_email,
            "subject": subject,
            "event_type": event_type,
            "has_html": html_body is not None,
        }
        self.sent_emails_log.append(record)

        if not settings.EMAIL_ENABLED:
            logger.info("EmailService [Dev Mode]: Email simulated for event '%s' to recipient.", event_type)
            return True

        # External SMTP delivery
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.EMAIL_FROM
            msg["To"] = recipient_email

            msg.attach(MIMEText(text_body, "plain", "utf-8"))
            if html_body:
                msg.attach(MIMEText(html_body, "html", "utf-8"))

            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
                if settings.SMTP_USE_TLS:
                    server.starttls()
                if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                    server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                server.send_message(msg)

            logger.info("EmailService: Dispatched email for event '%s'.", event_type)
            return True
        except Exception as exc:
            # Never let email failures crash API endpoints
            logger.warning("EmailService: SMTP delivery failed for event '%s': %s", event_type, str(exc))
            return False


email_service = EmailService()
