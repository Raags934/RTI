import json
import pytest

from src.lambdas.delete_function_membership.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - delete_function_membership uses pathParameters and queryStringParameters."""
    return {
        "pathParameters": {"function_id": "1", "user_id": "5"},
        "queryStringParameters": {"deassigned_by": "2"},
        "body": None
    }


def test_delete_function_membership_success(monkeypatch, base_event):
    """Happy path: function membership is deleted successfully"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: DELETE - returns deleted record
        if call_count[0] == 1:
            assert "DELETE FROM function_membership" in query
            assert params == [1, 5]
            return [{"id": 1, "function_id": 1, "user_id": 5}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Function membership deleted successfully" in body["message"]
    assert call_count[0] == 2


def test_delete_function_membership_missing_function_id(monkeypatch, base_event):
    """If function_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when function_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = {"user_id": "5"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "function_id is required" in body["message"]


def test_delete_function_membership_missing_user_id(monkeypatch, base_event):
    """If user_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when user_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = {"function_id": "1"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_delete_function_membership_missing_deassigned_by(monkeypatch, base_event):
    """If deassigned_by is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when deassigned_by is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["queryStringParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "deassigned_by is required" in body["message"]


def test_delete_function_membership_not_found(monkeypatch, base_event):
    """If DELETE returns no rows -> 404 via not_found_error."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Function membership not found" in body["message"]


def test_delete_function_membership_invalid_integers(monkeypatch, base_event):
    """If function_id, user_id, or deassigned_by are not valid integers -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid integers")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = {"function_id": "invalid", "user_id": "5"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "must be valid integers" in body["message"]


def test_delete_function_membership_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function_membership.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
