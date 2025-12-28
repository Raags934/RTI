import json
import pytest

from src.lambdas.franchises.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


# CREATE Tests
def test_create_franchise_success(monkeypatch):
    """Happy path: Creates franchise successfully"""
    
    def fake_execute(query, params=None):
        return [{"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"franchise_name": "Vision Care", "franchise_code": "VC"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert body["message"] == "Franchise created successfully"
    assert "data" in body


def test_create_franchise_missing_name(monkeypatch):
    """Should return 400 when franchise_name is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"franchise_code": "VC"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "franchise_name is required" in body["message"]


def test_create_franchise_missing_code(monkeypatch):
    """Should return 400 when franchise_code is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"franchise_name": "Vision Care"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "franchise_code is required" in body["message"]


# GET ALL Tests
def test_get_all_franchises_success(monkeypatch):
    """Happy path: Returns list of franchises"""
    
    rows = [
        {"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False},
        {"franchise_id": 2, "franchise_name": "Neuroscience", "franchise_code": "NS", "flag_soft_lock": False}
    ]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert len(body["data"]) == 2


def test_get_all_franchises_empty(monkeypatch):
    """Should return empty list when no franchises exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["data"] == []


# UPDATE Tests
def test_update_franchise_success(monkeypatch):
    """Happy path: Updates franchise successfully"""
    
    def fake_execute(query, params=None):
        return [{"franchise_id": 1, "franchise_name": "Updated Name", "franchise_code": "UN", "flag_soft_lock": False}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"franchise_name": "Updated Name"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["message"] == "Franchise updated successfully"


def test_update_franchise_not_found(monkeypatch):
    """Should return 404 when franchise doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"franchise_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "not found" in body["message"].lower()


# DELETE Tests
def test_delete_franchise_success(monkeypatch):
    """Happy path: Deletes franchise successfully"""
    
    def fake_execute(query, params=None):
        return [{"franchise_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"flag_soft_lock": True})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["message"] == "Franchise deleted successfully"


def test_delete_franchise_not_found(monkeypatch):
    """Should return 404 when franchise doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"flag_soft_lock": True})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


# Error Handling Tests
def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.franchises.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
