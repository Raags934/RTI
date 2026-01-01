import json
import pytest

from src.lambdas.user_roles.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_user_role_success(monkeypatch):
    """Happy path: Creates user role assignment successfully"""
    
    # Define responses in order they'll be called
    responses = [
        [],  # First call: SELECT to check existence - returns empty (no existing record)
        [{"id": 1, "user_id": 1, "role_id": 2, "assigned_by": 3, "assigned_at": "2025-01-01"}]  # Second call: INSERT RETURNING - returns created record
    ]
    
    def fake_execute(query, params=None):
        return responses.pop(0)
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.user_roles.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 1, "role_id": 2, "assigned_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "User role created successfully" in body["message"]
    assert body["data"]["user_id"] == 1
    assert body["data"]["role_id"] == 2


def test_create_user_role_missing_user_id(monkeypatch):
    """Should return 400 when user_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"role_id": 2, "assigned_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_create_user_role_missing_role_id(monkeypatch):
    """Should return 400 when role_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 1, "assigned_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "role_id is required" in body["message"]


def test_create_user_role_missing_assigned_by(monkeypatch):
    """Should return 400 when assigned_by is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 1, "role_id": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "assigned_by is required" in body["message"]


def test_create_user_role_already_exists(monkeypatch):
    """Should return 400 when role assignment already exists"""
    
    # Define responses in order they'll be called
    responses = [
        [{"user_id": 1, "role_id": 2}]  # First call: SELECT to check existence - returns existing record
    ]
    
    def fake_execute(query, params=None):
        return responses.pop(0)
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.user_roles.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 1, "role_id": 2, "assigned_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "already exists" in body["message"]


def test_delete_user_role_success(monkeypatch):
    """Happy path: Deletes user role assignment successfully"""
    
    def fake_execute(query, params=None):
        return [{"id": 1, "user_id": 1, "role_id": 2}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.user_roles.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"user_id": "1", "role_id": "2"},
        "queryStringParameters": {"deassigned_by": "3"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "User role deleted successfully" in body["message"]


def test_delete_user_role_missing_deassigned_by(monkeypatch):
    """Should return 400 when deassigned_by is missing"""
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"user_id": "1", "role_id": "2"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "deassigned_by is required" in body["message"]


def test_delete_user_role_not_found(monkeypatch):
    """Should return 404 when role assignment doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.user_roles.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"user_id": "1", "role_id": "2"},
        "queryStringParameters": {"deassigned_by": "3"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "not found" in body["message"]


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.user_roles.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 1, "role_id": 2, "assigned_by": 3})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
