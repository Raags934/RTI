import json
import pytest

from src.lambdas.delete_function.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - delete_function uses pathParameters."""
    return {
        "pathParameters": {"id": "1"},
        "body": None
    }


def test_delete_function_success(monkeypatch, base_event):
    """Happy path where UPDATE returns a row."""
    
    def fake_execute(query, params):
        if "UPDATE functions SET flag_soft_lock" in query:
            assert params == ["1"]
            return [{"function_id": 1}]
        # Audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Function deleted successfully"


def test_delete_function_missing_id(monkeypatch, base_event):
    """If id is missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Function ID is required" in body["message"]


def test_delete_function_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404 via not_found_error."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Function not found" in body["message"]


def test_delete_function_with_deleted_by_in_body(monkeypatch, base_event):
    """Test delete_function with deleted_by in request body for audit tracking."""
    
    def fake_execute(query, params):
        if "UPDATE functions" in query:
            return [{"function_id": 1}]
        # Audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"deleted_by": 5})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Function deleted successfully"


def test_delete_function_with_invalid_json_body(monkeypatch, base_event):
    """Test delete_function with invalid JSON body - should still succeed."""
    
    def fake_execute(query, params):
        if "UPDATE functions" in query:
            return [{"function_id": 1}]
        # Audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "invalid json string"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    # Should use default user_id of 2 when body parsing fails
    assert body["message"] == "Function deleted successfully"


def test_delete_function_with_updated_by_fallback(monkeypatch, base_event):
    """Test delete_function with updated_by instead of deleted_by."""
    
    def fake_execute(query, params):
        if "UPDATE functions" in query:
            return [{"function_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"updated_by": 7})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Function deleted successfully"


def test_delete_function_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
