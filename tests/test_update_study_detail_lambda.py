import json
import pytest

from src.lambdas.update_study_detail.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_study_detail_success(monkeypatch):
    """Happy path: Updates study detail successfully"""
    
    def fake_execute(query, params):
        if "UPDATE study_details" in query:
            return [{
                "study_id": 1,
                "idea_id": 1,
                "study_type": "Study",
                "research_question": "Updated question",
                "updated_by": 2
            }]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_study_detail.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "research_question": "Updated question",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Study detail updated successfully" in body["message"]


def test_update_study_detail_not_found(monkeypatch):
    """Should return 404 when study detail not found"""
    
    def fake_execute(query, params):
        if "UPDATE study_details" in query:
            return []  # No rows updated
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_study_detail.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({
            "research_question": "Updated question",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Study detail not found" in body["message"]


def test_update_study_detail_invalid_study_type(monkeypatch):
    """Should return 400 when study_type is invalid"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "study_type": "InvalidType",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "study_type must be 'Pilot' or 'Study'" in body["message"]
