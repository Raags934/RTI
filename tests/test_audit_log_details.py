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
    # Verify change description for first entry
    assert first_entry["change_description"] == "Idea created with id: 123"
    assert first_entry["previous_state"] == {}
    
    # Verify second entry
    second_entry = body["data"][1]
    assert second_entry["audit_id"] == 2
    assert second_entry["action"] == "PUT"
    assert second_entry["changed_fields"]["status_id"] == 2
    assert second_entry["changed_fields"]["pathway_id"] == 5
    assert second_entry["changed_by"]["user_id"] == 3
    assert second_entry["changed_by"]["name"] == "Jane Smith"
    # Verify change description for second entry
    assert "Status ID updated from '1' to '2'" in second_entry["change_description"]
    assert "Research Pathway" in second_entry["change_description"]
    # Verify previous state
    assert second_entry["previous_state"]["status_id"] == 1
    assert second_entry["previous_state"]["pathway_id"] is None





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


def test_audit_trail_with_research_pathway_change(monkeypatch):
    """Test audit trail when only research_pathway field changes"""
    mock_audit_logs = [
        {
            "audit_id": 1,
            "entity_type": "ideas",
            "entity_id": 456,
            "action": "POST",
            "changed_fields": {"title": "Test Idea", "pathway_id": 3, "created_by": 2},
            "changed_at": "2024-01-10T10:00:00",
            "changed_by": {"user_id": 2, "name": "User One", "email": "user1@example.com"}
        },
        {
            "audit_id": 2,
            "entity_type": "ideas",
            "entity_id": 456,
            "action": "PUT",
            "changed_fields": {"pathway_id": 5},
            "changed_at": "2024-01-10T11:00:00",
            "changed_by": {"user_id": 3, "name": "User Two", "email": "user2@example.com"}
        }
    ]
    
    monkeypatch.setattr('src.lambdas.audit_log_details.main.execute_query', lambda *args, **kwargs: mock_audit_logs)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "456"}
    }
    
    response = lambda_handler(event, None)
    body = json.loads(response["body"])
    
    # First log: creation
    assert body["data"][0]["change_description"] == "Idea created with id: 456"
    
    # Second log: only pathway_id changed
    assert body["data"][1]["change_description"] == "Research Pathway updated from '3' to '5'"
    assert body["data"][1]["previous_state"]["pathway_id"] == 3


def test_audit_trail_with_multiple_fields_change(monkeypatch):
    """Test audit trail when multiple fields change (product_id and brand_id)"""
    mock_audit_logs = [
        {
            "audit_id": 1,
            "entity_type": "ideas",
            "entity_id": 789,
            "action": "POST",
            "changed_fields": {"title": "Multi Field Test", "product_id": 10, "brand_id": 20, "created_by": 2},
            "changed_at": "2024-01-10T10:00:00",
            "changed_by": {"user_id": 2, "name": "User One", "email": "user1@example.com"}
        },
        {
            "audit_id": 2,
            "entity_type": "ideas",
            "entity_id": 789,
            "action": "PUT",
            "changed_fields": {"product_id": 15, "brand_id": 25},
            "changed_at": "2024-01-10T11:00:00",
            "changed_by": {"user_id": 3, "name": "User Two", "email": "user2@example.com"}
        }
    ]
    
    monkeypatch.setattr('src.lambdas.audit_log_details.main.execute_query', lambda *args, **kwargs: mock_audit_logs)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "789"}
    }
    
    response = lambda_handler(event, None)
    body = json.loads(response["body"])
    
    # First log: creation
    assert body["data"][0]["change_description"] == "Idea created with id: 789"
    
    # Second log: product_id and brand_id changed
    change_desc = body["data"][1]["change_description"]
    assert "Product ID updated from '10' to '15'" in change_desc
    assert "Brand ID updated from '20' to '25'" in change_desc
    assert body["data"][1]["previous_state"]["product_id"] == 10
    assert body["data"][1]["previous_state"]["brand_id"] == 20


def test_audit_trail_with_progressive_updates(monkeypatch):
    """Test audit trail with multiple progressive updates"""
    mock_audit_logs = [
        {
            "audit_id": 1,
            "entity_type": "ideas",
            "entity_id": 999,
            "action": "POST",
            "changed_fields": {"title": "Progressive Test", "status_id": 1, "created_by": 2},
            "changed_at": "2024-01-10T10:00:00",
            "changed_by": {"user_id": 2, "name": "User One", "email": "user1@example.com"}
        },
        {
            "audit_id": 2,
            "entity_type": "ideas",
            "entity_id": 999,
            "action": "PUT",
            "changed_fields": {"pathway_id": 3},
            "changed_at": "2024-01-10T11:00:00",
            "changed_by": {"user_id": 2, "name": "User One", "email": "user1@example.com"}
        },
        {
            "audit_id": 3,
            "entity_type": "ideas",
            "entity_id": 999,
            "action": "PUT",
            "changed_fields": {"product_id": 5, "brand_id": 8},
            "changed_at": "2024-01-10T12:00:00",
            "changed_by": {"user_id": 3, "name": "User Two", "email": "user2@example.com"}
        },
        {
            "audit_id": 4,
            "entity_type": "ideas",
            "entity_id": 999,
            "action": "PUT",
            "changed_fields": {"status_id": 2},
            "changed_at": "2024-01-10T13:00:00",
            "changed_by": {"user_id": 3, "name": "User Two", "email": "user2@example.com"}
        }
    ]
    
    monkeypatch.setattr('src.lambdas.audit_log_details.main.execute_query', lambda *args, **kwargs: mock_audit_logs)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "999"}
    }
    
    response = lambda_handler(event, None)
    body = json.loads(response["body"])
    
    # First log: creation
    assert body["data"][0]["change_description"] == "Idea created with id: 999"
    assert body["data"][0]["previous_state"] == {}
    
    # Second log: pathway_id set (null to 3)
    assert "Research Pathway set to '3'" in body["data"][1]["change_description"]
    assert body["data"][1]["previous_state"]["pathway_id"] is None
    
    # Third log: product_id and brand_id set
    change_desc_3 = body["data"][2]["change_description"]
    assert "Product ID set to '5'" in change_desc_3
    assert "Brand ID set to '8'" in change_desc_3
    
    # Fourth log: status_id updated from 1 to 2
    assert "Status ID updated from '1' to '2'" in body["data"][3]["change_description"]
    assert body["data"][3]["previous_state"]["status_id"] == 1
