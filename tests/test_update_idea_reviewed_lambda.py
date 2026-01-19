import json
import pytest

from src.lambdas.update_idea_reviewed.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_reviewed_success(monkeypatch):
    """Happy path: PUT /ideas/{id}/reviewed with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 5}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 6}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_reviewed.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "updated_by": 2,
            "comment": "Reviewed and approved"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Idea reviewed successfully" in body["message"]


def test_update_idea_reviewed_missing_id(monkeypatch):
    """Error when idea ID is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {},
        "body": json.dumps({"updated_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea ID is required" in body["message"]


def test_update_idea_reviewed_missing_body(monkeypatch):
    """Error when body is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]
