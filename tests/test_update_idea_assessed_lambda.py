import json
import pytest

from src.lambdas.update_idea_assessed.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_assessed_success(monkeypatch):
    """Happy path: PUT /ideas/{id}/assessed with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 6}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 7, "pos": 75.5}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_assessed.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "pos": 75.5,
            "pos_reasons": "Good potential for success",
            "updated_by": 2,
            "comment": "Assessed successfully"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Idea assessed successfully" in body["message"]


def test_update_idea_assessed_missing_pos(monkeypatch):
    """Error when pos is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "pos_reasons": "Test reasons",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "pos is required" in body["message"]


def test_update_idea_assessed_missing_pos_reasons(monkeypatch):
    """Error when pos_reasons is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "pos": 75.5,
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "pos_reasons is required" in body["message"]
