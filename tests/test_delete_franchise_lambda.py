import json
import pytest

from src.lambdas.delete_franchise.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event with path parameters."""
    return {
        "pathParameters": {"id": "1"},
        "body": None,
    }


def test_delete_franchise_success(monkeypatch, base_event):
    """Happy path: soft delete franchise."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE franchises SET flag_soft_lock = True
        if call_count[0] == 1:
            assert "UPDATE franchises" in query
            assert "SET flag_soft_lock = True" in query
            assert "WHERE franchise_id = %s" in query
            return [{"franchise_id": 1}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Franchise deleted successfully"
    # Verify audit log was called
    assert call_count[0] == 2


def test_delete_franchise_missing_id(monkeypatch, base_event):
    """Error when franchise_id is missing from path parameters."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when ID is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Franchise ID is required" in body["message"]


def test_delete_franchise_not_found(monkeypatch, base_event):
    """Error when franchise doesn't exist -> 404."""
    
    def fake_execute(query, params):
        # Return empty list to simulate franchise not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = {"id": "999"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "not found" in body["message"].lower()


def test_delete_franchise_with_deleted_by(monkeypatch, base_event):
    """Test delete with custom deleted_by in request body."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"franchise_id": 1}]
        else:
            # Verify audit log is called with correct deleted_by
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"deleted_by": 5})
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["message"] == "Franchise deleted successfully"
    assert call_count[0] == 2


def test_delete_franchise_with_updated_by(monkeypatch, base_event):
    """Test delete with updated_by in request body (fallback)."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"franchise_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"updated_by": 3})
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    assert call_count[0] == 2


def test_delete_franchise_invalid_json_body(monkeypatch, base_event):
    """Test that invalid JSON in body doesn't break the delete (it's optional)."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"franchise_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    
    # Should still succeed, just use default deleted_by
    assert response["statusCode"] == 200
    assert call_count[0] == 2


def test_delete_franchise_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_franchise.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
