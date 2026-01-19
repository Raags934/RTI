import json
import pytest

from src.lambdas.get_comments_by_entity.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_get_comments_by_entity_success(monkeypatch):
    """Happy path: Returns list of comments for an entity"""
    
    rows = [{
        "comment_id": 1,
        "entity_type": "ideas",
        "entity_id": 1,
        "comment_text": "First comment",
        "comment_date": "2025-12-30T12:00:00",
        "updated_at": None,
        "is_active": True,
        "flag_soft_lock": False,
        "parent_comment_id": None,
        "commented_by": {
            "user_id": 2,
            "name": "John Doe",
            "email": "john@example.com"
        }
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_comments_by_entity.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "1"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "commented_by" in body["data"][0]
    assert body["data"][0]["entity_type"] == "ideas"


def test_get_comments_by_entity_missing_id(monkeypatch):
    """Should return 400 when entity_id is missing"""
    event = {
        "httpMethod": "GET",
        "pathParameters": None,
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "entity_id is required" in body["message"]


def test_get_comments_by_entity_empty_result(monkeypatch):
    """Should return 200 with empty array when no comments found"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_comments_by_entity.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "999"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["data"] == []
