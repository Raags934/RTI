import json
import pytest

from src.lambdas.delete_dropdown_value.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - delete_dropdown_value uses pathParameters."""
    return {
        "pathParameters": {"id": "1"},
        "body": None
    }


def test_delete_dropdown_value_success(monkeypatch, base_event):
    """Happy path where UPDATE returns a row."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # Note: dropdown_values uses is_active = True (not flag_soft_lock)
        if "UPDATE dropdown_values SET is_active" in query:
            assert params == ["1"]
            return [{"value_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_dropdown_value.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Dropdown value deleted successfully"


def test_delete_dropdown_value_missing_id(monkeypatch, base_event):
    """If id is missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_dropdown_value.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Dropdown value ID is required" in body["message"]


def test_delete_dropdown_value_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_dropdown_value.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Dropdown value not found" in body["message"]
