import json
import pytest

from src.lambdas.update_comment.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_comment_success(monkeypatch):
    """Happy path: Updates comment successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "comment_id": 1,
            "entity_type": "ideas",
            "entity_id": 1,
            "comment_text": "Updated comment text",
            "is_active": True
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_comment.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"comment_text": "Updated comment text"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Comment updated successfully" in body["message"]


def test_update_comment_not_found(monkeypatch):
    """Should return 404 when comment doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_comment.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"comment_text": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Comment not found" in body["message"]


def test_update_comment_missing_id(monkeypatch):
    """Should return 400 when comment_id is missing"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": None,
        "body": json.dumps({"comment_text": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Comment ID is required" in body["message"]


def test_update_comment_missing_body(monkeypatch):
    """Should return 400 when body is missing"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]
