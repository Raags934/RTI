import json
import pytest

from src.lambdas.comments.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_comment_success(monkeypatch):
    """Happy path: Creates comment successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "comment_id": 1, 
            "entity_type": "ideas",
            "entity_id": 1,
            "comment_text": "This is a test comment",
            "commented_by": 2,
            "comment_date": "2025-12-30T12:00:00",
            "is_active": True,
            "flag_soft_lock": False,
            "parent_comment_id": None
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "entity_type": "ideas",
            "entity_id": 1,
            "comment_text": "This is a test comment",
            "commented_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Comment created successfully" in body["message"]


def test_create_comment_missing_entity_type(monkeypatch):
    """Should return 400 when entity_type is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "entity_id": 1,
            "comment_text": "Test comment",
            "commented_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "entity_type is required" in body["message"]


def test_create_comment_invalid_entity_type(monkeypatch):
    """Should return 400 when entity_type is invalid"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "entity_type": "invalid_type",
            "entity_id": 1,
            "comment_text": "Test comment",
            "commented_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "entity_type must be 'ideas' or 'study_details'" in body["message"]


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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"entity_id": "1"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "commented_by" in body["data"][0]
    assert body["data"][0]["entity_type"] == "ideas"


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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"comment_text": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Comment not found" in body["message"]


def test_delete_comment_success(monkeypatch):
    """Happy path: Soft deletes comment successfully"""
    
    def fake_execute(query, params=None):
        return [{"comment_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "999"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.comments.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"entity_id": "1"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
