import json
import pytest

from src.lambdas.delete_comment.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_delete_comment_success(monkeypatch):
    """Happy path: Soft deletes comment successfully"""
    
    def fake_execute(query, params=None):
        return [{"comment_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_comment.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"deleted_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Comment deleted successfully" in body["message"]


def test_delete_comment_not_found(monkeypatch):
    """Should return 404 when comment doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_comment.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "999"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Comment not found" in body["message"]


def test_delete_comment_missing_id(monkeypatch):
    """Should return 400 when comment_id is missing"""
    event = {
        "httpMethod": "DELETE",
        "pathParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Comment ID is required" in body["message"]


def test_delete_comment_with_updated_by(monkeypatch):
    """Test delete_comment with updated_by in request body for audit tracking"""
    
    def fake_execute(query, params=None):
        return [{"comment_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_comment.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"updated_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Comment deleted successfully" in body["message"]
