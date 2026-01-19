import json
import pytest

from src.lambdas.get_study_details_by_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_get_study_details_by_idea_success(monkeypatch):
    """Happy path: Returns list of study details for an idea"""
    
    rows = [{
        "study_id": 1,
        "idea_id": 1,
        "study_type": "Pilot",
        "research_question": "What is the efficacy?",
        "status_id": 17,
        "created_by": {
            "user_id": 2,
            "name": "John Doe",
            "email": "john@example.com"
        },
        "updated_by": None
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_study_details_by_idea.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "1"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert body["data"][0]["study_type"] == "Pilot"


def test_get_study_details_missing_idea_id(monkeypatch):
    """Should return 400 when idea_id is missing"""
    event = {
        "httpMethod": "GET",
        "pathParameters": {}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea_id is required" in body["message"]
