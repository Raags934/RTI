import json
import pytest

from src.lambdas.update_brand.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_brand uses pathParameters and body."""
    return {
        "pathParameters": {"id": "1"},
        "body": json.dumps({"brand_name": "Updated Brand"})
    }


def test_update_brand_success(monkeypatch, base_event):
    """Happy path: brand is updated and returned with therapeutic_area object."""
    
    brand_with_ta = {
        "brand_id": 1,
        "brand_name": "Updated Brand",
        "flag_soft_lock": False,
        "therapeutic_area": {
            "ta_id": 1,
            "ta_name": "Ophthalmology",
            "franchise_id": 5,
            "flag_soft_lock": False
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE brands, returns brand_id
        if call_count[0] == 1:
            assert "UPDATE brands" in query
            assert "RETURNING brand_id" in query
            # Params are all body values + brand_id at the end
            assert params[-1] == "1"
            return [{"brand_id": 1}]
        # Second call: SELECT with JOIN to get brand with therapeutic_area
        elif call_count[0] == 2:
            assert "SELECT" in query
            assert "json_build_object" in query
            assert "LEFT JOIN therapeutic_areas" in query
            return [brand_with_ta]
        # Third call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["brand_id"] == 1
    assert body["data"]["brand_name"] == "Updated Brand"
    assert "therapeutic_area" in body["data"]
    assert body["data"]["therapeutic_area"]["ta_id"] == 1
    assert body["data"]["therapeutic_area"]["ta_name"] == "Ophthalmology"
    assert body["message"] == "Brand updated successfully"
    # Verify all three queries were called
    assert call_count[0] == 3



def test_update_brand_missing_id(monkeypatch, base_event):
    """If id missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Brand ID is required" in body["message"]


def test_update_brand_missing_body(monkeypatch, base_event):
    """If body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_update_brand_invalid_json(monkeypatch, base_event):
    """If body is invalid JSON -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with invalid JSON")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_update_brand_empty_body(monkeypatch, base_event):
    """If body is empty object -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called with empty body")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "No fields provided for update" in body["message"]


def test_update_brand_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404 via not_found_error."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Brand not found" in body["message"]


def test_update_brand_multiple_fields(monkeypatch, base_event):
    """Test updating multiple fields at once."""
    
    brand_with_ta = {
        "brand_id": 1,
        "brand_name": "New Brand Name",
        "flag_soft_lock": False,
        "therapeutic_area": {
            "ta_id": 2,
            "ta_name": "Surgical",
            "franchise_id": 3,
            "flag_soft_lock": False
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE brands, returns brand_id
        if call_count[0] == 1:
            assert "UPDATE brands" in query
            return [{"brand_id": 1}]
        # Second call: SELECT with JOIN
        elif call_count[0] == 2:
            return [brand_with_ta]
        # Third call: audit log
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = json.dumps({
        "brand_name": "New Brand Name",
        "ta_id": 2,
        "description": "Updated description"
    })
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["brand_name"] == "New Brand Name"
    assert "therapeutic_area" in body["data"]
    assert body["data"]["therapeutic_area"]["ta_id"] == 2
    assert body["data"]["therapeutic_area"]["ta_name"] == "Surgical"



def test_update_brand_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_brand.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
