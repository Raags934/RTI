import json
import pytest

from src.lambdas.add_franchise.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_franchise only uses 'body'."""
    return {
        "body": None,
    }


def test_add_franchise_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row."""
    
    inserted_row = {"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False}
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: INSERT into franchises
        if call_count[0] == 1:
            assert "INSERT INTO franchises" in query
            assert isinstance(params, list)
            return [inserted_row]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Vision Care", "franchise_code": "VC"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["franchise_id"] == 1
    assert body["data"]["franchise_name"] == "Vision Care"
    assert body["message"] == "Franchise created successfully"
    # Verify audit log was called
    assert call_count[0] == 2


def test_add_franchise_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_add_franchise_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_add_franchise_missing_franchise_name(monkeypatch, base_event):
    """Error when franchise_name is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when franchise_name is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    payload = {"franchise_code": "VC"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "franchise_name is required" in body["message"]


def test_add_franchise_missing_franchise_code(monkeypatch, base_event):
    """Error when franchise_code is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when franchise_code is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Vision Care"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "franchise_code is required" in body["message"]


def test_add_franchise_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    payload = {"franchise_name": "Vision Care", "franchise_code": "VC"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_add_franchise_with_additional_fields(monkeypatch, base_event):
    """Test creating franchise with additional optional fields."""
    
    inserted_row = {
        "franchise_id": 2,
        "franchise_name": "Neuroscience",
        "franchise_code": "NS",
        "description": "Neuroscience franchise",
        "flag_soft_lock": False
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [inserted_row]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_franchise.main", fake_execute)
    
    payload = {
        "franchise_name": "Neuroscience",
        "franchise_code": "NS",
        "description": "Neuroscience franchise"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert body["data"]["franchise_id"] == 2
    assert body["data"]["description"] == "Neuroscience franchise"
