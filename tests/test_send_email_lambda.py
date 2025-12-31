import json
import pytest

from src.lambdas.send_email.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_send_email_success(monkeypatch):
    """Happy path: Sends email successfully"""
    
    # Mock the send_email function from email_service_env
    def fake_send_email(to_email, subject, body):
        return True
    
    # Mock execute_query for notification insertion
    def fake_execute(query, params=None):
        return [{"notification_id": 1, "idea_id": 1, "event": "A-Z", "recipient_email": "test@example.com", "status": "Sent", "sent_at": "2025-01-01"}]
    
    monkeypatch.setattr("src.lambdas.send_email.main.send_email", fake_send_email)
    patch_both_execute_functions(monkeypatch, "src.lambdas.send_email.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "to_email": "test@example.com",
            "subject": "Test Email",
            "body": "This is a test email"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Email sent successfully" in body["message"]


def test_send_email_missing_idea_id(monkeypatch):
    """Should return 400 when idea_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "to_email": "test@example.com",
            "subject": "Test",
            "body": "Test body"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "idea_id is required" in body["message"]


def test_send_email_missing_to_email(monkeypatch):
    """Should return 400 when to_email is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "subject": "Test",
            "body": "Test body"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Recipient email address is required" in body["message"]


def test_send_email_missing_subject(monkeypatch):
    """Should return 400 when subject is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "to_email": "test@example.com",
            "body": "Test body"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "subject is required" in body["message"]


def test_send_email_missing_body(monkeypatch):
    """Should return 400 when body is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "to_email": "test@example.com",
            "subject": "Test"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "body is required" in body["message"]


def test_send_email_invalid_email_format(monkeypatch):
    """Should return 400 when email format is invalid"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "to_email": "invalid-email",
            "subject": "Test",
            "body": "Test body"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Invalid email" in body["message"]


def test_send_email_service_failure(monkeypatch):
    """Should return 500 when email service fails"""
    
    # Mock the send_email function to raise an exception
    def fake_send_email(to_email, subject, body):
        raise Exception("SMTP connection failed")
    
    # Mock execute_query for notification insertion
    def fake_execute(query, params=None):
        return [{"notification_id": 1, "idea_id": 1, "event": "A-Z", "recipient_email": "test@example.com", "status": "Failed", "sent_at": "2025-01-01"}]
    
    monkeypatch.setattr("src.lambdas.send_email.main.send_email", fake_send_email)
    patch_both_execute_functions(monkeypatch, "src.lambdas.send_email.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "to_email": "test@example.com",
            "subject": "Test",
            "body": "Test body"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert "Internal server error" in body["message"]


def test_send_email_missing_request_body(monkeypatch):
    """Should return 400 when request body is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_send_email_invalid_json(monkeypatch):
    """Should return 400 when JSON is invalid"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": "invalid json"
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Invalid JSON" in body["message"]
