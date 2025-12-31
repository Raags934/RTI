"""
Send Email Lambda Function

This Lambda function sends emails to specified recipients.
Accepts email parameters via POST request and sends email using configured email service.

For local testing: Uses email_service_env (SMTP)
For AWS deployment: Switch to email_service (AWS SES)

Request Body:
    {
        "idea_id": 123,
        "to_email": "recipient@example.com",
        "subject": "Email Subject",
        "body": "Email body content"
    }

Response:
    Success (200): {"message": "Email sent successfully"}
    Error (400): {"error": "Validation error message"}
    Error (500): {"error": "Internal server error"}
"""

import json
import logging
import re

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_EMAIL_TO_REQUIRED,
    ERR_EMAIL_SUBJECT_REQUIRED,
    ERR_EMAIL_BODY_REQUIRED,
    ERR_EMAIL_INVALID,
    MSG_EMAIL_SENT,
    HTTP_200_OK,
    METHOD_POST
)
from src.helpers.errors import (
    bad_request_error,
    handle_error
)
from src.helpers.http import ok_response
from src.utils.db_connection_env import execute_query
from src.helpers.audit_helper import log_audit

# Import email service - switch between local and AWS
# For local testing: use email_service_env
# For AWS deployment: use email_service
from src.utils.email_service_env import send_email

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def validate_email(email):
    """
    Validate email address format.
    
    Args:
        email (str): Email address to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def lambda_handler(event, context):
    """
    Lambda handler for sending emails.
    
    Args:
        event (dict): Lambda event containing request data
        context: Lambda context object
        
    Returns:
        dict: HTTP response with status code and body
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        # Get request body
        body_str = event.get("body")
        if body_str is None:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        # Parse JSON body
        try:
            payload = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Extract and validate required fields
        idea_id = payload.get("idea_id")
        to_email = payload.get("to_email")
        subject = payload.get("subject")
        body = payload.get("body")
        
        # Validation
        if not idea_id:
            raise bad_request_error("idea_id is required")
        
        if not to_email:
            raise bad_request_error(ERR_EMAIL_TO_REQUIRED)
        
        if not validate_email(to_email):
            raise bad_request_error(ERR_EMAIL_INVALID)
        
        if not subject:
            raise bad_request_error(ERR_EMAIL_SUBJECT_REQUIRED)
        
        if not body:
            raise bad_request_error(ERR_EMAIL_BODY_REQUIRED)
        
        # Initialize notification variables
        notification_id = None
        notification_status = "Failed"
        email_sent = False
        email_error = None
        
        # Try to send email
        try:
            logger.info(f"Sending email to: {to_email} for idea_id: {idea_id}")
            response = send_email(
                to_email=to_email,
                subject=subject,
                body=body
            )
            logger.info(f"Email sent successfully: {response}")
            email_sent = True
            notification_status = "Sent"
            
        except Exception as email_err:
            logger.error(f"Failed to send email: {str(email_err)}")
            notification_status = "Failed"
            email_error = email_err
        
        # Insert notification entry regardless of email send result
        try:
            notification_query = """
                INSERT INTO notifications (idea_id, event, recipient_email, status, sent_at)
                VALUES (%s, %s, %s, %s, NOW())
                RETURNING notification_id, idea_id, event, recipient_email, status, sent_at;
            """
            notification_params = [idea_id, "A-Z", to_email, notification_status]
            notification_result = execute_query(notification_query, notification_params)
            print("check the @@@@@@@@@@@2 notification_result", notification_result)
            if notification_result and len(notification_result) > 0:
                print("check the @@@@@@@true@@@@2 notification_result", notification_result)
                notification_id = notification_result[0]["notification_id"]
                logger.info(f"Notification entry created: notification_id={notification_id}, status={notification_status}")
                
                # Create audit log entry for notification
                try:
                    log_audit(
                        entity_type="notifications",
                        entity_id=notification_id,
                        changed_fields={
                            "idea_id": idea_id,
                            "event": "A-Z",
                            "recipient_email": to_email,
                            "status": notification_status
                        },
                        action=METHOD_POST,
                        changed_by=payload.get("changed_by", 2)
                    )
                    logger.info(f"Audit log created for notification_id={notification_id}")
                except Exception as audit_err:
                    # Log audit error but don't fail the main operation
                    logger.error(f"Failed to create audit log: {str(audit_err)}")
            else:
                logger.warning("Notification entry creation returned no rows")
                
        except Exception as notif_err:
            # Log notification insertion error but don't fail the main operation
            logger.error(f"Failed to create notification entry: {str(notif_err)}")
        
        # If email sending failed, raise the error after creating notification
        if not email_sent and email_error:
            raise email_error
        
        # Return success response
        return ok_response(
            message=MSG_EMAIL_SENT,
            status_code=HTTP_200_OK,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)


if __name__ == "__main__":
    """
    Local testing block.
    Run this file directly to test the Lambda function locally.
    """
    import json
    
    # Test payload
    payload = {
        "idea_id": 1,
        "to_email": "test@example.com",
        "subject": "Test Email from Lambda",
        "body": "This is a test email sent from the send_email Lambda function."
    }
    
    # Create mock event
    event = {
        "httpMethod": "POST",
        "path": "/send-email",
        "headers": {"Content-Type": "application/json"},
        "queryStringParameters": None,
        "pathParameters": None,
        "requestContext": {"requestId": "local-123", "stage": "dev"},
        "body": json.dumps(payload),
        "isBase64Encoded": False,
    }
    
    print("=" * 70)
    print("Testing Send Email Lambda Locally")
    print("=" * 70)
    print(f"Event: {json.dumps(event, indent=2)}")
    print("-" * 70)
    
    # Execute lambda
    response = lambda_handler(event, context=None)
    
    print(f"Response: {json.dumps(response, indent=2)}")
    print("=" * 70)
