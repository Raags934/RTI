import json
import pytest

from src.lambdas.add_function.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_function only uses 'body'."""
    return {
        "body": None,
    }


def test_add_function_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row."""
    
    inserted_row = {"function_id": 1, "function_type": "Research", "function_name": "R&D", "description": "Research and Development", "flag_soft_lock": False}
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: INSERT into functions
        if call_count[0] == 1:
            assert "INSERT INTO functions" in query
            assert isinstance(params, list)
            return [inserted_row]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    payload = {"function_type": "Research", "function_name": "R&D", "description": "Research and Development"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["function_id"] == 1
    assert body["data"]["function_name"] == "R&D"
    assert body["message"] == "Function created successfully"
    # Verify audit log was called
    assert call_count[0] == 2


def test_add_function_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_add_function_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_add_function_missing_function_type(monkeypatch, base_event):
    """Error when function_type is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when function_type is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    payload = {"function_name": "R&D", "description": "Research and Development"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "function_type is required" in body["message"]


def test_add_function_missing_function_name(monkeypatch, base_event):
    """Error when function_name is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when function_name is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    payload = {"function_type": "Research", "description": "Research and Development"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "function_name is required" in body["message"]


def test_add_function_missing_description(monkeypatch, base_event):
    """Error when description is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when description is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    payload = {"function_type": "Research", "function_name": "R&D"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "description is required" in body["message"]


def test_add_function_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_function.main", fake_execute)
    
    payload = {"function_type": "Research", "function_name": "R&D", "description": "Research and Development"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
