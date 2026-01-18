import json
import pytest

from src.lambdas.update_product.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Base event with path parameters."""
    return {
        "pathParameters": {"id": "1"},
        "body": None,
    }


def test_update_product_success(monkeypatch, base_event):
    """Happy path: valid update with product_id and brand object returned."""
    
    product_with_brand = {
        "product_id": 1,
        "product_name": "Updated Eye Drops",
        "product_type": "Medical",
        "flag_soft_lock": False,
        "brand": {
            "brand_id": 1,
            "brand_name": "Systane",
            "ta_id": 1,
            "flag_soft_lock": False
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE products, returns product_id
        if call_count[0] == 1:
            assert "UPDATE products" in query
            assert "RETURNING product_id" in query
            assert "WHERE product_id = %s" in query
            return [{"product_id": 1}]
        # Second call: SELECT with JOIN to get product with brand
        elif call_count[0] == 2:
            assert "SELECT" in query
            assert "json_build_object" in query
            assert "LEFT JOIN brands" in query
            return [product_with_brand]
        # Third call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    payload = {"product_name": "Updated Eye Drops"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert body["data"]["product_name"] == "Updated Eye Drops"
    assert "brand" in body["data"]
    assert body["data"]["brand"]["brand_id"] == 1
    assert body["data"]["brand"]["brand_name"] == "Systane"
    assert body["message"] == "Product updated successfully"
    # Verify all three queries were called
    assert call_count[0] == 3


def test_update_product_missing_id(monkeypatch):
    """Error when product_id is missing from path parameters."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when ID is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    event = {
        "pathParameters": None,
        "body": json.dumps({"product_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Product ID is required" in body["message"]


def test_update_product_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_update_product_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_update_product_not_found(monkeypatch, base_event):
    """Should return 404 when product doesn't exist."""
    
    def fake_execute(query, params):
        # Return empty list to simulate product not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    payload = {"product_name": "Updated"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Product not found" in body["message"]


def test_update_product_no_fields(monkeypatch, base_event):
    """Error when no update fields are provided -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with empty data")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "No fields provided for update" in body["message"]


def test_update_product_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    payload = {"product_name": "Updated"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_update_product_multiple_fields(monkeypatch, base_event):
    """Test updating multiple fields at once."""
    
    product_with_brand = {
        "product_id": 1,
        "product_name": "New Name",
        "product_type": "Updated Type",
        "flag_soft_lock": False,
        "brand": {
            "brand_id": 2,
            "brand_name": "Alcon",
            "ta_id": 2,
            "flag_soft_lock": False
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE products, returns product_id
        if call_count[0] == 1:
            # Verify multiple SET clauses
            assert "product_name = %s" in query
            assert "product_type = %s" in query
            return [{"product_id": 1}]
        # Second call: SELECT with JOIN
        elif call_count[0] == 2:
            return [product_with_brand]
        # Third call: audit log
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_product.main", fake_execute)
    
    payload = {
        "product_name": "New Name",
        "product_type": "Updated Type"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["data"]["product_name"] == "New Name"
    assert body["data"]["product_type"] == "Updated Type"
    assert "brand" in body["data"]
    assert body["data"]["brand"]["brand_id"] == 2
    assert body["data"]["brand"]["brand_name"] == "Alcon"
