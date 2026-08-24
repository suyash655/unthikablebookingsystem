import resend
from app.core.config import settings

if settings.EMAIL_PROVIDER.lower() == "resend" and settings.EMAIL_API_KEY:
    resend.api_key = settings.EMAIL_API_KEY

async def send_email(to_email: str, subject: str, html_body: str, attachments: list = None):
    # In a production system, this should ideally be pushed to a background task queue like Celery.
    # For now, we execute it directly.
    if settings.APP_ENV == "development" or not settings.EMAIL_API_KEY:
        print(f"--- MOCK EMAIL TO {to_email} ---")
        print(f"Subject: {subject}")
        print(f"Body: {html_body[:200]}...")
        if attachments:
            print(f"Attachments: {len(attachments)} files")
        print("--------------------------------")
        return

    try:
        payload = {
            "from": settings.EMAIL_FROM,
            "to": [to_email],
            "subject": subject,
            "html": html_body,
        }
        if attachments:
            payload["attachments"] = attachments
            
        # Resend SDK is synchronous, so in async context we'd ideally run it in a threadpool
        import asyncio
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, lambda: resend.Emails.send(payload))
    except Exception as e:
        import logging
        logging.error(f"Failed to send email to {to_email}: {e}")
