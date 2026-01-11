import pytest
import json
from src.lambdas.audit_log_details.main import lambda_handler


def test_get_audit_logs_by_idea_id_success(monkeypatch):
    """Test successful retrieval of audit logs for an idea"""
    # Mock execute_query to return sample audit logs in chronological order
    mock_audit_logs = [
        {
            "audit_id": 1,
            "entity_type": "ideas",
            "entity_id": 123,
            "action": "POST",
            "changed_fields": {"title": "New Idea", "status_id": 1, "created_by": 2},
            "changed_at": "2024-01-10T10:00:00",
            "changed_by": {
                "user_id": 2,
                "name": "John Doe",
                "email": "john.doe@example.com"
            }
        },
        {
            "audit_id": 2,
            "entity_type": "ideas",
            "entity_id": 123,
            "action": "PUT",
            "changed_fields": {"status_id": 2, "pathway_id": 5},
            "changed_at": "2024-01-10T11:00:00",
            "changed_by": {
                "user_id": 3,
                "name": "Jane Smith",
                "email": "jane.smith@example.com"
            }
        }
    ]
    
    monkeypatch.setattr('src.lambdas.audit_log_details.main.execute_query', lambda *args, **kwargs: mock_audit_logs)
    
    # Create test event
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "123"}
    }
    
    # Call lambda handler
    response = lambda_handler(event, None)
    
    # Verify response
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert len(body["data"]) == 2
    
    # Verify first entry
    first_entry = body["data"][0]
    assert first_entry["audit_id"] == 1
    assert first_entry["action"] == "POST"
    assert first_entry["entity_type"] == "ideas"
    assert first_entry["entity_id"] == 123
    assert first_entry["changed_fields"]["title"] == "New Idea"
    assert first_entry["changed_fields"]["status_id"] == 1
    assert first_entry["changed_by"]["user_id"] == 2
    assert first_entry["changed_by"]["name"] == "John Doe"
    
    # Verify second entry
    second_entry = body["data"][1]
    assert second_entry["audit_id"] == 2
    assert second_entry["action"] == "PUT"
    assert second_entry["changed_fields"]["status_id"] == 2
    assert second_entry["changed_fields"]["pathway_id"] == 5
    assert second_entry["changed_by"]["user_id"] == 3
    assert second_entry["changed_by"]["name"] == "Jane Smith"





def test_get_audit_logs_missing_idea_id():
    """Test error when idea_id is missing"""
    event = {
        "httpMethod": "GET",
        "pathParameters": None
    }
    
    response = lambda_handler(event, None)
    
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "message" in body
    assert body["message"] == "Idea_id is required"


def test_get_audit_logs_empty_result(monkeypatch):
    """Test when no audit logs are found for the idea"""
    monkeypatch.setattr('src.lambdas.audit_log_details.main.execute_query', lambda *args, **kwargs: [])
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "999"}
    }
    
    response = lambda_handler(event, None)
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"] == []


def test_get_audit_logs_invalid_method():
    """Test error when using unsupported HTTP method"""
    event = {
        "httpMethod": "POST",
        "pathParameters": {"id": "123"}
    }
    
    response = lambda_handler(event, None)
    
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "message" in body
    assert body["message"] == "Method POST not allowed"
