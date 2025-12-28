import json
import pytest

from src.lambdas.dropdown_values.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_dropdown_value_success(monkeypatch):
    """Happy path: Creates dropdown value successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "value_id": 1,
            "value_code": "TEST",
            "value_label": "Test Value",
            "is_active": True,
            "sort_order": 1,
            "type": {"type_id": 1, "type_name": "Test Type", "description": "Test"}
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"type_id": 1, "value_label": "Test Value", "value_code": "TEST"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Dropdown value created successfully" in body["message"]


def test_create_dropdown_value_missing_type_id(monkeypatch):
    """Should return 400 when type_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"value_label": "Test Value"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_create_dropdown_value_missing_label(monkeypatch):
    """Should return 400 when value_label is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"type_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_dropdown_values_success(monkeypatch):
    """Happy path: Returns list of dropdown values with nested type"""
    
    rows = [{
        "value_id": 1,
        "value_code": "TEST",
        "value_label": "Test Value",
        "is_active": True,
        "sort_order": 1,
        "type": {"type_id": 1, "type_name": "Test Type", "description": "Test"}
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert "type" in body["data"][0]


def test_update_dropdown_value_success(monkeypatch):
    """Happy path: Updates dropdown value successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "value_id": 1,
            "value_label": "Updated Value",
            "type": {"type_id": 1, "type_name": "Test Type", "description": "Test"}
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"value_label": "Updated Value"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_dropdown_value_not_found(monkeypatch):
    """Should return 404 when dropdown value doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"value_label": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_dropdown_value_success(monkeypatch):
    """Happy path: Deletes dropdown value successfully (uses is_active)"""
    
    def fake_execute(query, params=None):
        return [{"value_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"is_active": False})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.dropdown_values.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
