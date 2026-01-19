import json
import pytest

from src.lambdas.update_study_detail_need_info.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_study_detail_need_info_success(monkeypatch):
    """Happy path: Marks study detail as needing more information"""
    
    def fake_execute(query, params):
        if "SELECT study_id, idea_id, status_id" in query:
            return [{"study_id": 1, "idea_id": 1, "status_id": 17}]
        elif "SELECT status_id FROM ideas" in query:
            return [{"status_id": 6}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 7}]
        elif "UPDATE study_details" in query:
            return [{"study_id": 1, "status_id": 18}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_study_detail_need_info.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "comment": "Need more information about endpoints",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Study detail marked as needing more information" in body["message"]


def test_update_study_detail_need_info_not_found(monkeypatch):
    """Should return 404 when study detail not found"""
    
    def fake_execute(query, params):
        if "SELECT study_id, idea_id, status_id" in query:
            return []  # Not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_study_detail_need_info.main", fake_execute)
    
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
    assert "Study detail not found" in body["message"]
