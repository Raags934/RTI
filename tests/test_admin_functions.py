import json
import pytest

from src.lambdas.functions.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_function_success(monkeypatch):
    """Happy path: Creates function successfully"""
    
    def fake_execute(query, params=None):
        return [{"function_id": 1, "function_type": "EVIDENCE_FUNCTION", "function_name": "HR", "description": "Health Reform", "flag_soft_lock": False}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_type": "EVIDENCE_FUNCTION", "function_name": "HR", "description": "Health Reform"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Function created successfully" in body["message"]


def test_create_function_missing_type(monkeypatch):
    """Should return 400 when function_type is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_name": "HR", "description": "Health Reform"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_create_function_missing_description(monkeypatch):
    """Should return 400 when description is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"function_type": "EVIDENCE_FUNCTION", "function_name": "HR"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_functions_success(monkeypatch):
    """Happy path: Returns list of functions"""
    
    rows = [
        {"function_id": 1, "function_type": "EVIDENCE_FUNCTION", "function_name": "HR", "description": "Health Reform", "flag_soft_lock": False},
        {"function_id": 2, "function_type": "BUSINESS_FUNCTION", "function_name": "Marketing", "description": "Marketing Dept", "flag_soft_lock": False}
    ]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 2


def test_update_function_success(monkeypatch):
    """Happy path: Updates function successfully"""
    
    def fake_execute(query, params=None):
        return [{"function_id": 1, "function_name": "Updated Function"}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"function_name": "Updated Function"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_function_not_found(monkeypatch):
    """Should return 404 when function doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"function_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_function_success(monkeypatch):
    """Happy path: Deletes function successfully"""
    
    def fake_execute(query, params=None):
        return [{"function_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_delete_function_not_found(monkeypatch):
    """Should return 404 when function doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "999"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.functions.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500

