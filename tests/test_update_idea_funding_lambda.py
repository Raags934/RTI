import json
import pytest

from src.lambdas.update_idea_funding.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_funding_success(monkeypatch):
    """Happy path: PUT /ideas/{id}/funding with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 11}]
        elif "SELECT value_code" in query and "FROM dropdown_values" in query:
            return [{"value_code": "FUNDED"}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 14, "funding_source": "FUNDED"}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_funding.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "value_id": 10,
            "updated_by": 2,
            "comment": "Funding approved"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Idea funding updated successfully" in body["message"]


def test_update_idea_funding_missing_value_id(monkeypatch):
    """Error when value_id is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "value_id is required" in body["message"]
