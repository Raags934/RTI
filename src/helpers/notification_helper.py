"""
Reusable Notification Helper

This module provides reusable functionality for sending email notifications
with template support, storing notification records, and creating audit logs.

Can be used across all lambdas (add_idea, delete_idea, update_idea, etc.)
"""

import logging
import re
from src.utils.db_connection_env import execute_query
from src.utils.email_service_env import send_email
from src.helpers.audit_helper import log_audit
from src.utils.constants import (
    METHOD_POST,
    ERR_NOTIFICATION_TEMPLATE_NOT_FOUND,
    ERR_USER_NOT_FOUND
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def get_notification_template(event):
    """
    Fetch notification template from notification_templates table by event.
    
    Args:
        event (str): Event name (e.g., 'IDEA_SUBMITTED', 'IDEA_DELETED')
        
    Returns:
        dict: Template record with template_id, subject_template, body_template
        None: If template not found
    """
    try:
        query = """
            SELECT template_id, template_name, event, subject_template, body_template
            FROM notification_templates
            WHERE event = %s
            LIMIT 1;
        """
        rows = execute_query(query, [event])
        
        if rows and len(rows) > 0:
            logger.info(f"Template found for event: {event}")
            return rows[0]
        else:
            logger.warning(f"No template found for event: {event}")
            return None
            
    except Exception as e:
        logger.error(f"Error fetching notification template: {str(e)}")
        return None


def get_user_info(user_id):
    """
    Fetch user information from users table.
    
    Args:
        user_id (int): User ID
        
    Returns:
        dict: User record with user_id, name, email
        None: If user not found
    """
    try:
        query = """
            SELECT user_id, name, email
            FROM users
            WHERE user_id = %s
            LIMIT 1;
        """
        rows = execute_query(query, [user_id])
        
        if rows and len(rows) > 0:
            logger.info(f"User found: {rows[0]['name']} ({rows[0]['email']})")
            return rows[0]
        else:
            logger.warning(f"No user found with user_id: {user_id}")
            return None
            
    except Exception as e:
        logger.error(f"Error fetching user info: {str(e)}")
        return None


def replace_template_variables(template, variables):
    """
    Replace template variables with actual values.
    
    Args:
        template (str): Template string with placeholders like {{ variable_name }}
        variables (dict): Dictionary of variable names and values
        
    Returns:
        str: Template with replaced values
        
    Example:
        template = "Hello {{ user_name }}, your idea {{ idea_id }} was submitted"
        variables = {"user_name": "John", "idea_id": "123"}
        result = "Hello John, your idea 123 was submitted"
    """
    result = template
    for key, value in variables.items():
        placeholder = f"{{{{ {key} }}}}"
        result = result.replace(placeholder, str(value))
    
    return result


def send_notification_email(entity_id, entity_type, user_id, event, additional_variables=None):
    """
    Send notification email with template support, store notification, and create audit log.
    
    This is the main reusable function that orchestrates the entire notification process.
    
    Args:
        entity_id (int): ID of the entity (idea_id, study_id, etc.)
        entity_type (str): Type of entity ('ideas', 'study_details', etc.)
        user_id (int): User ID to send notification to (created_by, updated_by, etc.)
        event (str): Event name to fetch template (e.g., 'IDEA_SUBMITTED', 'IDEA_DELETED')
        additional_variables (dict, optional): Additional variables for template replacement
        
    Returns:
        dict: Notification record if successful, None if failed
        
    Example:
        # For idea submission
        send_notification_email(
            entity_id=123,
            entity_type='ideas',
            user_id=1,
            event='IDEA_SUBMITTED'
        )
        
        # For idea deletion with additional context
        send_notification_email(
            entity_id=123,
            entity_type='ideas',
            user_id=1,
            event='IDEA_DELETED',
            additional_variables={'deletion_reason': 'Duplicate'}
        )
    """
    notification_record = None
    
    try:
        logger.info(f"Starting notification process for {entity_type} ID {entity_id}, event: {event}")
        
        # 1. Fetch notification template
        template = get_notification_template(event)
        if not template:
            logger.error(f"Template not found for event: {event}")
            return None
        
        # 2. Fetch user information
        user = get_user_info(user_id)
        if not user:
            logger.error(f"User not found with ID: {user_id}")
            return None
        
        # 3. Prepare template variables
        variables = {
            'idea_id': entity_id,  # Keep as idea_id for backward compatibility with templates
            'user_name': user['name']
        }
        
        # Add any additional variables
        if additional_variables:
            variables.update(additional_variables)
        
        # 4. Replace template variables in subject and body
        subject = replace_template_variables(template['subject_template'], variables)
        body = replace_template_variables(template['body_template'], variables)
        
        logger.info(f"Template variables replaced. Subject: {subject}")
        
        # 5. Send email
        email_status = 'Failed'
        try:
            logger.info(f"Sending email to: {user['email']}")
            send_email(
                to_email=user['email'],
                subject=subject,
                body=body
            )
            email_status = 'Sent'
            logger.info(f"Email sent successfully to {user['email']}")
        except Exception as email_err:
            logger.error(f"Failed to send email: {str(email_err)}")
            email_status = 'Failed'
        
        # 6. Store notification record (regardless of email send status)
        try:
            notification_query = """
                INSERT INTO notifications (
                    idea_id, template_id, event, recipient_email, 
                    subject, body, status, sent_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                RETURNING notification_id, idea_id, template_id, event, 
                          recipient_email, subject, body, status, sent_at;
            """
            notification_params = [
                entity_id,
                template['template_id'],
                event,
                user['email'],
                subject,
                body,
                email_status
            ]
            
            notification_result = execute_query(notification_query, notification_params)
            
            if notification_result and len(notification_result) > 0:
                notification_record = notification_result[0]
                logger.info(f"Notification record created: notification_id={notification_record['notification_id']}")
                
                # 7. Create audit log entry for notification
                try:
                    log_audit(
                        entity_type='notifications',
                        entity_id=notification_record['notification_id'],
                        changed_fields={
                            'notification_id': notification_record['notification_id'],
                            'idea_id': notification_record['idea_id'],
                            'template_id': notification_record['template_id'],
                            'event': notification_record['event'],
                            'recipient_email': notification_record['recipient_email'],
                            'subject': notification_record['subject'],
                            'body': notification_record['body'],
                            'status': notification_record['status'],
                            'sent_at': str(notification_record['sent_at'])
                        },
                        action=METHOD_POST,
                        changed_by=user_id
                    )
                    logger.info(f"Audit log created for notification_id={notification_record['notification_id']}")
                except Exception as audit_err:
                    logger.error(f"Failed to create audit log: {str(audit_err)}")
            else:
                logger.warning("Notification record creation returned no rows")
                
        except Exception as notif_err:
            logger.error(f"Failed to create notification record: {str(notif_err)}")
        
        return notification_record
        
    except Exception as e:
        logger.error(f"Notification process failed: {str(e)}")
        return None
