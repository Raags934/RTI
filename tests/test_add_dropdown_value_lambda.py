import json
import pytest

from src.lambdas.add_dropdown_value.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_dropdown_value only uses 'body'."""
    return {
        "body": None,
    }


def test_add_dropdown_value_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row."""
    
    inserted_row = {
        "value_id": 1,
        "value_code": "TEST",
        "value_label": "Test Value",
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
        # First call: INSERT with nested type object
        if call_count[0] == 1:
            assert "INSERT INTO dropdown_values" in query or "WITH inserted AS" in query
            return [inserted_row]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_dropdown_value.main", fake_execute)
    
    payload = {"type_id": 1, "value_label": "Test Value", "value_code": "TEST"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["value_id"] == 1
    assert body["data"]["value_label"] == "Test Value"
    assert body["message"] == "Dropdown value created successfully"
    assert call_count[0] == 2


def test_add_dropdown_value_missing_type_id(monkeypatch, base_event):
    """Error when type_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when type_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_dropdown_value.main", fake_execute)
    
    payload = {"value_label": "Test Value"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "type_id is required" in body["message"]


def test_add_dropdown_value_missing_value_label(monkeypatch, base_event):
    """Error when value_label is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when value_label is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_dropdown_value.main", fake_execute)
    
    payload = {"type_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "value_label is required" in body["message"]
