import json
import pytest

from src.lambdas.update_function.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_function uses pathParameters and body."""
    return {
        "pathParameters": {"id": "1"},
        "body": json.dumps({"function_name": "Updated Function"})
    }


def test_update_function_success(monkeypatch, base_event):
    """Happy path: function is updated and returned."""
    
    updated_row = {"function_id": 1, "function_type": "Research", "function_name": "Updated Function", "description": "Updated description"}
    
    def fake_execute(query, params):
        if "UPDATE functions" in query:
            # Params are all body values + function_id at the end
            assert params[-1] == "1"
            return [updated_row]
        # Audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["function_id"] == 1
    assert body["data"]["function_name"] == "Updated Function"
    assert body["message"] == "Function updated successfully"


def test_update_function_missing_id(monkeypatch, base_event):
    """If id missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Function ID is required" in body["message"]


def test_update_function_missing_body(monkeypatch, base_event):
    """If body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_update_function_invalid_json(monkeypatch, base_event):
    """If body is invalid JSON -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_update_function_empty_body(monkeypatch, base_event):
    """If body is empty object -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with empty body")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "No fields provided for update" in body["message"]


def test_update_function_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404 via not_found_error."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Function not found" in body["message"]


def test_update_function_multiple_fields(monkeypatch, base_event):
    """Test updating multiple fields at once."""
    
    updated_row = {
        "function_id": 1,
        "function_type": "Marketing",
        "function_name": "New Function Name",
        "description": "Updated description"
    }
    
    def fake_execute(query, params):
        if "UPDATE functions" in query:
            return [updated_row]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({
        "function_type": "Marketing",
        "function_name": "New Function Name",
        "description": "Updated description"
    })
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["function_name"] == "New Function Name"
    assert body["data"]["function_type"] == "Marketing"


def test_update_function_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_function.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
