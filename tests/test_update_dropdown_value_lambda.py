import json
import pytest

from src.lambdas.update_dropdown_value.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_dropdown_value uses pathParameters and body."""
    return {
        "pathParameters": {"id": "1"},
        "body": json.dumps({"value_label": "Updated Value"})
    }


def test_update_dropdown_value_success(monkeypatch, base_event):
    """Happy path: dropdown value is updated and returned."""
    
    updated_row = {
        "value_id": 1,
        "value_code": "UPD",
        "value_label": "Updated Value",
        "is_active": True,
        "sort_order": 1,
        "type": {
            "type_id": 1,
            "type_name": "Test Type",
            "description": "Test"
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if "UPDATE dropdown_values" in query or "WITH updated AS" in query:
            return [updated_row]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_dropdown_value.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["value_id"] == 1
    assert body["data"]["value_label"] == "Updated Value"
    assert body["message"] == "Dropdown value updated successfully"


def test_update_dropdown_value_missing_id(monkeypatch, base_event):
    """If id missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_dropdown_value.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Dropdown value ID is required" in body["message"]


def test_update_dropdown_value_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_dropdown_value.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Dropdown value not found" in body["message"]
