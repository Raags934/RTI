import json
import pytest

from src.lambdas.update_idea_data_checker.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_data_checker_success(monkeypatch):
    """Happy path: PUT /ideas/{id}/data-checker with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 8}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 9}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_data_checker.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "updated_by": 2,
            "comment": "Data checked successfully"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Data checker completed successfully" in body["message"]
