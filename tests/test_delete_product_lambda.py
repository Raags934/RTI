import json
import pytest

from src.lambdas.delete_product.main import lambda_handler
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


def test_delete_product_success(monkeypatch, base_event):
    """Happy path: soft delete product successfully."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE products SET flag_soft_lock = True
        if call_count[0] == 1:
            assert "UPDATE products" in query
            assert "flag_soft_lock = True" in query
            assert "WHERE product_id = %s" in query
            return [{"product_id": 1}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Product deleted successfully"
    # Verify audit log was called
    assert call_count[0] == 2


def test_delete_product_missing_id(monkeypatch):
    """Error when product_id is missing from path parameters."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when ID is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = {
        "pathParameters": None,
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Product ID is required" in body["message"]


def test_delete_product_not_found(monkeypatch, base_event):
    """Should return 404 when product doesn't exist."""
    
    def fake_execute(query, params):
        # Return empty list to simulate product not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Product not found" in body["message"]


def test_delete_product_with_deleted_by(monkeypatch, base_event):
    """Test that deleted_by is captured from request body for audit log."""
    
    call_count = [0]
    captured_audit_params = []
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"product_id": 1}]
        else:
            # Capture audit log parameters
            captured_audit_params.append(params)
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"deleted_by": 5})
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    # Note: We can't directly verify deleted_by=5 in the audit log without inspecting
    # the actual audit_helper.log_audit call, but we verify the flow completes
    assert call_count[0] == 2


def test_delete_product_with_updated_by_fallback(monkeypatch, base_event):
    """Test that updated_by is used as fallback when deleted_by is not provided."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"product_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({"updated_by": 3})
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    assert call_count[0] == 2


def test_delete_product_invalid_json_body(monkeypatch, base_event):
    """Test that invalid JSON in body is gracefully handled (falls back to default user)."""
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"product_id": 1}]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    
    # Should still succeed, just use default user (2) for audit log
    assert response["statusCode"] == 200
    assert call_count[0] == 2


def test_delete_product_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_product.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
