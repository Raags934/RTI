import json
import pytest

from src.lambdas.products.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_product_success(monkeypatch):
    """Happy path: Creates product successfully"""
    
    def fake_execute(query, params=None):
        return [{"product_id": 1, "product_name": "Eye Drops", "product_type": "Medical", "flag_soft_lock": False}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"product_name": "Eye Drops", "product_type": "Medical", "brand_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Product created successfully" in body["message"]


def test_create_product_missing_name(monkeypatch):
    """Should return 400 when product_name is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"brand_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_products_success(monkeypatch):
    """Happy path: Returns list of products with nested brand"""
    
    rows = [{
        "product_id": 1, 
        "product_name": "Eye Drops",
        "product_type": "Medical",
        "flag_soft_lock": False,
        "brand": {"brand_id": 1, "brand_name": "Systane", "ta_id": 1, "flag_soft_lock": False}
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert "brand" in body["data"][0]


def test_update_product_success(monkeypatch):
    """Happy path: Updates product successfully"""
    
    def fake_execute(query, params=None):
        return [{"product_id": 1, "product_name": "Updated Product"}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"product_name": "Updated Product"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_product_not_found(monkeypatch):
    """Should return 404 when product doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"product_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_product_success(monkeypatch):
    """Happy path: Deletes product successfully"""
    
    def fake_execute(query, params=None):
        return [{"product_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.products.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500

