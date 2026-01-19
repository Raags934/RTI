import json
import pytest

from src.lambdas.add_comment.main import lambda_handler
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
            "stage_id": 2,
            "comment_text": "This is a test comment",
            "commented_by": 2,
            "comment_date": "2025-12-30T12:00:00",
            "is_active": True,
            "flag_soft_lock": False,
            "parent_comment_id": None
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_comment.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "entity_type": "ideas",
            "entity_id": 1,
            "stage_id": 2,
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
            "stage_id": 2,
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
            "stage_id": 2,
            "comment_text": "Test comment",
            "commented_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "entity_type must be 'ideas' or 'study_details'" in body["message"]


def test_create_comment_missing_body(monkeypatch):
    """Should return 400 when body is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_create_comment_missing_stage_id(monkeypatch):
    """Should return 400 when stage_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "entity_type": "ideas",
            "entity_id": 1,
            "comment_text": "Test comment",
            "commented_by": 2
        })
    }

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "stage_id is required" in body["message"]
