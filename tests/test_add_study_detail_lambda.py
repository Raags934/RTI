import json
import pytest

from src.lambdas.add_study_detail.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_add_study_detail_success(monkeypatch):
    """Happy path: Creates study detail successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "study_id": 1,
            "idea_id": 1,
            "study_type": "Pilot",
            "status_id": 17,
            "research_question": "What is the efficacy?",
            "created_by": 2
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_study_detail.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "Pilot",
            "research_question": "What is the efficacy?",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail created successfully" in body["message"]


def test_add_study_detail_update_draft_to_complete(monkeypatch):
    """Happy path: Updates draft study detail to complete"""
    
    def fake_execute(query, params):
        if "SELECT study_id, status_id" in query:
            return [{"study_id": 1, "status_id": 16}]  # Draft status
        elif "UPDATE study_details" in query:
            return [{
                "study_id": 1,
                "idea_id": 1,
                "study_type": "Study",
                "status_id": 17,  # Completed
                "updated_by": 2
            }]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_study_detail.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "body": json.dumps({
            "study_id": 1,
            "study_type": "Study",
            "research_question": "Updated question",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail created successfully" in body["message"]


def test_add_study_detail_missing_idea_id(monkeypatch):
    """Should return 400 when idea_id is missing"""
    event = {
        "httpMethod": "POST",
        "body": json.dumps({
            "study_type": "Pilot",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea_id is required" in body["message"]


def test_add_study_detail_invalid_study_type(monkeypatch):
    """Should return 400 when study_type is invalid"""
    event = {
        "httpMethod": "POST",
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "InvalidType",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "study_type must be 'Pilot' or 'Study'" in body["message"]
