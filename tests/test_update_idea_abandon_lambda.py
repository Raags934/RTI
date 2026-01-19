import json
import pytest

from src.lambdas.update_idea_abandon.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_abandon_success(monkeypatch):
    """Happy path: PUT /ideas/{id}/abandon with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 3}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 4}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_abandon.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "updated_by": 2,
            "comment": "Project abandoned"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Idea abandoned successfully" in body["message"]


def test_update_idea_abandon_not_found(monkeypatch):
    """Error when idea not found -> 404."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 3}]
        elif "UPDATE ideas" in query:
            return []  # No rows updated
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_abandon.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Idea not found" in body["message"]
