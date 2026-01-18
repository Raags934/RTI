import json
import pytest

from src.lambdas.get_all_products.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event for GET request."""
    return {}


def test_get_all_products_success(monkeypatch, base_event):
    """Happy path: Returns list of products with nested brand objects."""
    
    products = [
        {
            "product_id": 1,
            "product_name": "Eye Drops",
            "product_type": "Medical",
            "flag_soft_lock": False,
            "brand": {
                "brand_id": 1,
                "brand_name": "Systane",
                "ta_id": 1,
                "flag_soft_lock": False
            }
        },
        {
            "product_id": 2,
            "product_name": "Contact Lens Solution",
            "product_type": "Medical",
            "flag_soft_lock": False,
            "brand": {
                "brand_id": 2,
                "brand_name": "Opti-Free",
                "ta_id": 1,
                "flag_soft_lock": False
            }
        }
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM products" in query
        assert "LEFT JOIN brands" in query
        return products
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_products.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 2
    assert body["data"][0]["product_name"] == "Eye Drops"
    assert "brand" in body["data"][0]
    assert body["data"][0]["brand"]["brand_name"] == "Systane"


def test_get_all_products_empty(monkeypatch, base_event):
    """Returns empty array when no products exist."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_products.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert body["data"] == []


def test_get_all_products_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params=None):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_products.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_get_all_products_filters_soft_deleted(monkeypatch, base_event):
    """Verifies query filters out soft-deleted products."""
    
    products = [
        {
            "product_id": 1,
            "product_name": "Active Product",
            "product_type": "Medical",
            "flag_soft_lock": False,
            "brand": {"brand_id": 1, "brand_name": "Systane", "ta_id": 1, "flag_soft_lock": False}
        }
    ]
    
    def fake_execute(query, params=None):
        # Verify the query filters by flag_soft_lock
        assert "flag_soft_lock = FALSE" in query or "flag_soft_lock = False" in query
        return products
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_products.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert body["data"][0]["flag_soft_lock"] == False
