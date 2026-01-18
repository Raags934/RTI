import json
import pytest

from src.lambdas.get_all_dropdown_values.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_dropdown_values doesn't require any parameters."""
    return {}


def test_get_all_dropdown_values_success(monkeypatch, base_event):
    """Happy path: DB returns a list of dropdown values with nested type."""
    
    rows = [
        {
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
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM dropdown_values dv" in query
        assert "LEFT JOIN dropdown_types dt" in query
        assert "WHERE dv.is_active = TRUE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_dropdown_values.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 1
    assert body["data"][0]["value_label"] == "Test Value"
    assert "type" in body["data"][0]


def test_get_all_dropdown_values_empty_result(monkeypatch, base_event):
    """Test when no dropdown values are found - should return empty array."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_dropdown_values.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 0
