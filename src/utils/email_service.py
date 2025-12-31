"""
AWS SES Email Service

This module provides email sending functionality using AWS Simple Email Service (SES).
Used in production/AWS Lambda environment.

Environment Variables Required:
    - AWS_REGION: AWS region for SES (e.g., 'us-east-1')
    - SES_FROM_EMAIL: Verified sender email address in SES
    
Note: AWS credentials are automatically available in Lambda execution environment.
"""

import boto3
import os
import logging
from botocore.exceptions import ClientError
from src.helpers.errors import (
    email_configuration_error,
    email_authentication_error,
    email_recipient_error,
    email_connection_error,
    email_send_error
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def send_email(to_email, subject, body, from_email=None):
    """
    Send an email using AWS SES.
    
    Args:
        to_email (str): Recipient email address
        subject (str): Email subject line
        body (str): Email body content (plain text)
        from_email (str, optional): Sender email address. 
                                     If not provided, uses SES_FROM_EMAIL env variable.
    
    Returns:
        dict: Response from SES containing MessageId
        
    Raises:
        Exception: Email error from errors.py (email_configuration_error, email_recipient_error, etc.)
    """
    # Get AWS region from environment
    region = os.environ.get("AWS_REGION", "us-east-1")
    
    # Get sender email from parameter or environment
    sender = from_email or os.environ.get("SES_FROM_EMAIL")
    if not sender:
        raise email_configuration_error()
    
    # Create SES client
    ses_client = boto3.client('ses', region_name=region)
    
    try:
        logger.info(f"Sending email to {to_email} via AWS SES")
        
        # Send email
        response = ses_client.send_email(
            Source=sender,
            Destination={
                'ToAddresses': [to_email]
            },
            Message={
                'Subject': {
                    'Data': subject,
                    'Charset': 'UTF-8'
                },
                'Body': {
                    'Text': {
                        'Data': body,
                        'Charset': 'UTF-8'
                    }
                }
            }
        )
        
        logger.info(f"Email sent successfully. MessageId: {response['MessageId']}")
        return response
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        logger.error(f"SES Error [{error_code}]: {error_message}")
        
        # Map common SES error codes to specific error types
        if error_code == 'MessageRejected':
            # Email address not verified or rejected
            raise email_recipient_error(details=error_message) from e
        elif error_code == 'ConfigurationSetDoesNotExist':
            raise email_configuration_error(details=error_message) from e
        elif error_code in ['Throttling', 'ServiceUnavailable']:
            raise email_connection_error(details=error_message) from e
        else:
            raise email_send_error(details=error_message) from e
    except Exception as e:
        logger.error(f"Unexpected error sending email: {str(e)}")
        raise email_send_error(details=str(e)) from e
