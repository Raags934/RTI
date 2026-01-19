import json
import pytest

from src.lambdas.create_draft_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_draft_idea_success(monkeypatch):
    """Happy path: POST /ideas/draft with valid payload."""
    
    inserted_row = {"idea_id": 1}
    
    # Complete idea data from vw_idea
    complete_idea_data = {
        "idea_id": 1,
        "rti_year": 2030,
        "product_type": "ATP",
        "research_pathway": {
            "pathway_id": 1,
            "pathway_name": "Test Pathway"
        },
        "status": {
            "status_id": 1,
            "status_name": "Draft"
        }
    }
    
    def fake_execute(query, params):
        if "INSERT INTO ideas" in query:
            return [inserted_row]
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.create_draft_idea.main", fake_execute)
    
    # Mock notification helper
    def fake_send_notification(*args, **kwargs):
        pass
    monkeypatch.setattr("src.helpers.notification_helper.send_notification_email", fake_send_notification)
    
    event = {
        "httpMethod": "POST",
        "body": json.dumps({
            "pathway_id": 1,
            "rti_year": 2030,
            "product_type": "ATP",
            "product_id": 1,
            "brand_id": 1,
            "ta_id": 1,
            "franchise_id": 1,
            "created_by": 1
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "Draft idea created successfully" in body["message"]


def test_create_draft_idea_missing_body(monkeypatch):
    """Error when body is missing -> 400."""
    
    event = {
        "httpMethod": "POST",
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_create_draft_idea_invalid_json(monkeypatch):
    """Error when body is not valid JSON -> 400."""
    
    event = {
        "httpMethod": "POST",
        "body": "{invalid-json"
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Invalid JSON body" in body["message"]
