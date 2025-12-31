import json
import pytest

from src.lambdas.function_membership.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_function_membership_success(monkeypatch):
    """Happy path: Creates function membership successfully"""
    
    def fake_execute(query, params=None):
        return [{"function_id": 1, "user_id": 5, "assigned_by": 2, "assigned_at": "2025-01-01"}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.function_membership.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_id": 1, "user_id": 5, "assigned_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Function membership created successfully" in body["message"]
    assert body["data"]["function_id"] == 1
    assert body["data"]["user_id"] == 5


def test_create_function_membership_missing_function_id(monkeypatch):
    """Should return 400 when function_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"user_id": 5, "assigned_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "function_id is required" in body["message"]


def test_create_function_membership_missing_user_id(monkeypatch):
    """Should return 400 when user_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_id": 1, "assigned_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_create_function_membership_missing_assigned_by(monkeypatch):
    """Should return 400 when assigned_by is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_id": 1, "user_id": 5})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "assigned_by is required" in body["message"]


def test_create_function_membership_already_exists(monkeypatch):
    """Should return 400 when membership already exists"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        if call_count[0] == 1:
            # First call (INSERT) returns empty (conflict)
            return []
        else:
            # Second call (SELECT to check existence)
            return [{"function_id": 1, "user_id": 5}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.function_membership.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_id": 1, "user_id": 5, "assigned_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "already exists" in body["message"]


def test_delete_function_membership_success(monkeypatch):
    """Happy path: Deletes function membership successfully"""
    
    def fake_execute(query, params=None):
        return [{"function_id": 1, "user_id": 5}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.function_membership.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"function_id": "1", "user_id": "5"},
        "queryStringParameters": {"deassigned_by": "2"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Function membership deleted successfully" in body["message"]


def test_delete_function_membership_missing_deassigned_by(monkeypatch):
    """Should return 400 when deassigned_by is missing"""
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"function_id": "1", "user_id": "5"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "deassigned_by is required" in body["message"]


def test_delete_function_membership_not_found(monkeypatch):
    """Should return 404 when membership doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.function_membership.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"function_id": "1", "user_id": "5"},
        "queryStringParameters": {"deassigned_by": "2"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "not found" in body["message"]


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.function_membership.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_id": 1, "user_id": 5, "assigned_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
