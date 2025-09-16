from rest_framework_simplejwt.tokens import RefreshToken
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
import os

def send_email(subject, html_message, to_email, from_email=None):
    """
    Send HTML email to specified recipients
    Args:
        subject: Email subject
        html_message: HTML content of the email
        to_email: List of recipient emails
        from_email: Optional sender email (defaults to settings.EMAIL_HOST_USER)
    """
    from_email = from_email or settings.EMAIL_HOST_USER
    
    send_mail(
        subject=subject,
        message='',  # Empty text version
        html_message=html_message,
        from_email=from_email,
        recipient_list=to_email,
        fail_silently=False
    )

def send_verification_email(user):
    token = RefreshToken.for_user(user).access_token
    verify_link = f"{os.getenv('BACKEND_URLS')}/api/verify-email/?token={str(token)}"
    
    html_message = render_to_string(
        'email_verification.html',
        {'verify_link': verify_link}
    )
    
    send_email(
        subject="Verify your email",
        html_message=html_message,
        to_email=[user.email],
        from_email=settings.DEFAULT_FROM_EMAIL
    )

def send_password_reset_email(user):
    token = RefreshToken.for_user(user).access_token
    reset_link = f"{os.getenv('BACKEND_URLS')}/api/reset-password/?token={str(token)}"
    
    html_message = render_to_string(
        'password_reset_email.html',
        {'reset_link': reset_link}
    )
    
    send_email(
        subject="Password Reset Request",
        html_message=html_message,
        to_email=[user.email],
        from_email=settings.DEFAULT_FROM_EMAIL
    )
