import json
import pytest

from src.lambdas.update_franchise.main import lambda_handler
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


def test_update_franchise_success(monkeypatch, base_event):
    """Happy path: valid update with franchise_name."""
    
    updated_row = {"franchise_id": 1, "franchise_name": "Updated Vision Care", "franchise_code": "VC", "flag_soft_lock": False}
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE franchises
        if call_count[0] == 1:
            assert "UPDATE franchises" in query
            assert "WHERE franchise_id = %s" in query
            return [updated_row]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Updated Vision Care"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert body["data"]["franchise_name"] == "Updated Vision Care"
    assert body["message"] == "Franchise updated successfully"
    # Verify audit log was called
    assert call_count[0] == 2


def test_update_franchise_missing_id(monkeypatch, base_event):
    """Error when franchise_id is missing from path parameters."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when ID is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    event["body"] = json.dumps({"franchise_name": "Test"})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Franchise ID is required" in body["message"]


def test_update_franchise_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_update_franchise_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_update_franchise_not_found(monkeypatch, base_event):
    """Error when franchise doesn't exist -> 404."""
    
    def fake_execute(query, params):
        # Return empty list to simulate franchise not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Updated Name"}
    event = base_event.copy()
    event["pathParameters"] = {"id": "999"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "not found" in body["message"].lower()


def test_update_franchise_no_fields(monkeypatch, base_event):
    """Error when no update fields provided -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when no fields provided")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "No fields provided for update" in body["message"]


def test_update_franchise_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Updated Name"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_update_franchise_multiple_fields(monkeypatch, base_event):
    """Test updating multiple fields at once."""
    
    updated_row = {
        "franchise_id": 1,
        "franchise_name": "Updated Vision Care",
        "franchise_code": "UVC",
        "flag_soft_lock": False
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [updated_row]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_franchise.main", fake_execute)
    
    payload = {
        "franchise_name": "Updated Vision Care",
        "franchise_code": "UVC"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["data"]["franchise_name"] == "Updated Vision Care"
    assert body["data"]["franchise_code"] == "UVC"
