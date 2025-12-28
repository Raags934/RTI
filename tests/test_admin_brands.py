import json
import pytest

from src.lambdas.brands.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_brand_success(monkeypatch):
    """Happy path: Creates brand successfully"""
    
    def fake_execute(query, params=None):
        return [{"brand_id": 1, "brand_name": "Systane", "flag_soft_lock": False}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"brand_name": "Systane", "ta_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Brand created successfully" in body["message"]


def test_create_brand_missing_ta_id(monkeypatch):
    """Should return 400 when ta_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"brand_name": "Systane"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_brands_success(monkeypatch):
    """Happy path: Returns list of brands with nested therapeutic_area"""
    
    rows = [{
        "brand_id": 1, 
        "brand_name": "Systane",
        "flag_soft_lock": False,
        "therapeutic_area": {"ta_id": 1, "ta_name": "Glaucoma", "franchise_id": 1, "flag_soft_lock": False}
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "therapeutic_area" in body["data"][0]


def test_update_brand_success(monkeypatch):
    """Happy path: Updates brand successfully"""
    
    def fake_execute(query, params=None):
        return [{"brand_id": 1, "brand_name": "Updated Brand"}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"brand_name": "Updated Brand"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_brand_not_found(monkeypatch):
    """Should return 404 when brand doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"brand_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_brand_success(monkeypatch):
    """Happy path: Deletes brand successfully"""
    
    def fake_execute(query, params=None):
        return [{"brand_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.brands.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500

