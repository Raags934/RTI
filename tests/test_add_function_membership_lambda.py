import json
import pytest

from src.lambdas.add_function_membership.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_function_membership only uses 'body'."""
    return {
        "body": None,
    }


def test_add_function_membership_success(monkeypatch, base_event):
    """Happy path: Creates function membership successfully"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: SELECT to check existence - returns empty (no existing record)
        if call_count[0] == 1:
            assert "SELECT * FROM function_membership" in query
            return []
        # Second call: INSERT RETURNING - returns created record
        elif call_count[0] == 2:
            assert "INSERT INTO function_membership" in query
            return [{"id": 1, "function_id": 1, "user_id": 5, "assigned_by": 2, "assigned_at": "2025-01-01"}]
        # Third call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"function_id": 1, "user_id": 5, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Function membership created successfully" in body["message"]
    assert body["data"]["function_id"] == 1
    assert body["data"]["user_id"] == 5
    assert call_count[0] == 3  # Check existence + Insert + Audit


def test_add_function_membership_missing_function_id(monkeypatch, base_event):
    """Should return 400 when function_id is missing"""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when function_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"user_id": 5, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "function_id is required" in body["message"]


def test_add_function_membership_missing_user_id(monkeypatch, base_event):
    """Should return 400 when user_id is missing"""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when user_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"function_id": 1, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_add_function_membership_missing_assigned_by(monkeypatch, base_event):
    """Should return 400 when assigned_by is missing"""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when assigned_by is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"function_id": 1, "user_id": 5}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "assigned_by is required" in body["message"]


def test_add_function_membership_already_exists(monkeypatch, base_event):
    """Should return 400 when membership already exists"""
    
    def fake_execute(query, params=None):
        # SELECT to check existence - returns existing record
        if "SELECT * FROM function_membership" in query:
            return [{"function_id": 1, "user_id": 5}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"function_id": 1, "user_id": 5, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Function membership already exists" in body["message"]


def test_add_function_membership_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_add_function_membership_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Invalid JSON body" in body["message"]


def test_add_function_membership_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function_membership.main", fake_execute)
    
    payload = {"function_id": 1, "user_id": 5, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
