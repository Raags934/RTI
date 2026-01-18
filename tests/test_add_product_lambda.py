import json
import pytest

from src.lambdas.add_product.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_product only uses 'body'."""
    return {
        "body": None,
    }


def test_add_product_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row with brand object."""
    
    product_with_brand = {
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
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: INSERT into products, returns product_id
        if call_count[0] == 1:
            assert "INSERT INTO products" in query
            assert "RETURNING product_id" in query
            assert isinstance(params, list)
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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    payload = {"product_name": "Eye Drops", "brand_id": 1, "product_type": "Medical"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["product_id"] == 1
    assert body["data"]["product_name"] == "Eye Drops"
    assert "brand" in body["data"]
    assert body["data"]["brand"]["brand_id"] == 1
    assert body["data"]["brand"]["brand_name"] == "Systane"
    assert body["message"] == "Product created successfully"
    # Verify all three queries were called
    assert call_count[0] == 3


def test_add_product_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_add_product_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400 from bad_request_error."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_add_product_missing_product_name(monkeypatch, base_event):
    """Error when product_name is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when product_name is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    payload = {"brand_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "product_name is required" in body["message"]


def test_add_product_missing_brand_id(monkeypatch, base_event):
    """Error when brand_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when brand_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    payload = {"product_name": "Eye Drops"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "brand_id is required" in body["message"]


def test_add_product_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    payload = {"product_name": "Eye Drops", "brand_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_add_product_with_additional_fields(monkeypatch, base_event):
    """Test creating product with additional optional fields."""
    
    product_with_brand = {
        "product_id": 2,
        "product_name": "Contact Lens Solution",
        "product_type": "Medical",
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
        # First call: INSERT into products, returns product_id
        if call_count[0] == 1:
            assert "INSERT INTO products" in query
            return [{"product_id": 2}]
        # Second call: SELECT with JOIN
        elif call_count[0] == 2:
            return [product_with_brand]
        # Third call: audit log
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_product.main", fake_execute)
    
    payload = {
        "product_name": "Contact Lens Solution",
        "brand_id": 2,
        "product_type": "Medical",
        "description": "Advanced cleaning solution"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert body["data"]["product_id"] == 2
    assert "brand" in body["data"]
    assert body["data"]["brand"]["brand_id"] == 2
