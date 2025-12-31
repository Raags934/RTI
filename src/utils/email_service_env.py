"""
Local SMTP Email Service

This module provides email sending functionality using SMTP.
Used for local development and testing.

Environment Variables Required (in .env file):
    - SMTP_HOST: SMTP server hostname (e.g., 'smtp.gmail.com')
    - SMTP_PORT: SMTP server port (e.g., 587 for TLS)
    - SMTP_USERNAME: SMTP authentication username
    - SMTP_PASSWORD: SMTP authentication password (use App Password for Gmail)
    - SMTP_FROM_EMAIL: Sender email address
    
Example .env configuration for Gmail:
    SMTP_HOST=smtp.gmail.com
    SMTP_PORT=587
    SMTP_USERNAME=your-email@gmail.com
    SMTP_PASSWORD=your-app-password
    SMTP_FROM_EMAIL=your-email@gmail.com
"""

import smtplib
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from src.helpers.errors import (
    email_configuration_error,
    email_authentication_error,
    email_recipient_error,
    email_connection_error,
    email_send_error
)

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def send_email(to_email, subject, body, from_email=None):
    """
    Send an email using SMTP.
    
    Args:
        to_email (str): Recipient email address
        subject (str): Email subject line
        body (str): Email body content (plain text)
        from_email (str, optional): Sender email address. 
                                     If not provided, uses SMTP_FROM_EMAIL env variable.
    
    Returns:
        dict: Success response with message info
        
    Raises:
        Exception: Email error from errors.py (email_configuration_error, email_authentication_error, etc.)
    """
    # Get SMTP configuration from environment
    smtp_host = os.environ.get("SMTP_HOST")
    smtp_port = int(os.environ.get("SMTP_PORT", 587))
    smtp_username = os.environ.get("SMTP_USERNAME")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    sender = from_email or os.environ.get("SMTP_FROM_EMAIL")
    
    # Validate required configuration
    if not all([smtp_host, smtp_username, smtp_password, sender]):
        missing = []
        if not smtp_host: missing.append("SMTP_HOST")
        if not smtp_username: missing.append("SMTP_USERNAME")
        if not smtp_password: missing.append("SMTP_PASSWORD")
        if not sender: missing.append("SMTP_FROM_EMAIL")
        raise email_configuration_error(details=f"Missing: {', '.join(missing)}")
    
    try:
        logger.info(f"Sending email to {to_email} via SMTP ({smtp_host}:{smtp_port})")
        
        # Create message
        message = MIMEMultipart()
        message['From'] = sender
        message['To'] = to_email
        message['Subject'] = subject
        
        # Add body to email
        message.attach(MIMEText(body, 'plain'))
        
        # Create SMTP session
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()  # Enable TLS encryption
            server.login(smtp_username, smtp_password)
            
            # Send email
            text = message.as_string()
            server.sendmail(sender, to_email, text)
        
        logger.info(f"Email sent successfully to {to_email}")
        
        return {
            'MessageId': f'local-{to_email}-{subject[:20]}',
            'Status': 'Sent'
        }
        
    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"SMTP Authentication failed: {str(e)}")
        logger.error("Tip: For Gmail, use an App Password instead of your regular password")
        raise email_authentication_error(details=str(e)) from e
    except smtplib.SMTPRecipientsRefused as e:
        logger.error(f"SMTP Recipient refused: {str(e)}")
        raise email_recipient_error(details=str(e)) from e
    except smtplib.SMTPServerDisconnected as e:
        logger.error(f"SMTP Server disconnected: {str(e)}")
        raise email_connection_error(details=str(e)) from e
    except smtplib.SMTPException as e:
        logger.error(f"SMTP Error: {str(e)}")
        raise email_connection_error(details=str(e)) from e
    except (ConnectionError, TimeoutError, OSError) as e:
        logger.error(f"Connection error: {str(e)}")
        raise email_connection_error(details=str(e)) from e
    except Exception as e:
        logger.error(f"Unexpected error sending email: {str(e)}")
        raise email_send_error(details=str(e)) from e
