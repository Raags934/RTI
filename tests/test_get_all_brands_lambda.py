import json
import pytest

from src.lambdas.get_all_brands.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_brands doesn't require any parameters."""
    return {}


def test_get_all_brands_success(monkeypatch, base_event):
    """Happy path: DB returns a list of brands with nested therapeutic_area."""
    
    rows = [
        {
            "brand_id": 1,
            "brand_name": "Systane",
            "flag_soft_lock": False,
            "therapeutic_area": {
                "ta_id": 1,
                "ta_name": "Glaucoma",
                "franchise_id": 1,
                "flag_soft_lock": False
            }
        },
        {
            "brand_id": 2,
            "brand_name": "Alcon Vision",
            "flag_soft_lock": False,
            "therapeutic_area": {
                "ta_id": 2,
                "ta_name": "Retina",
                "franchise_id": 1,
                "flag_soft_lock": False
            }
        }
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM brands b" in query
        assert "LEFT JOIN therapeutic_areas ta" in query
        assert "WHERE b.flag_soft_lock = FALSE" in query
        assert "ORDER BY b.brand_id DESC" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_brands.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 2
    assert body["data"][0]["brand_name"] == "Systane"
    assert "therapeutic_area" in body["data"][0]
    assert body["data"][0]["therapeutic_area"]["ta_name"] == "Glaucoma"


def test_get_all_brands_empty_result(monkeypatch, base_event):
    """Test when no brands are found - should return empty array."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_brands.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 0


def test_get_all_brands_db_error(monkeypatch, base_event):
    """If DB raises, it should be handled by handle_error -> 500."""
    
    def fake_execute(query, params=None):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_brands.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_get_all_brands_with_null_therapeutic_area(monkeypatch, base_event):
    """Test brands with null therapeutic_area (edge case)."""
    
    rows = [
        {
            "brand_id": 3,
            "brand_name": "Orphan Brand",
            "flag_soft_lock": False,
            "therapeutic_area": None
        }
    ]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_brands.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert len(body["data"]) == 1
    assert body["data"][0]["therapeutic_area"] is None


def test_get_all_brands_filters_soft_locked(monkeypatch, base_event):
    """Verify that only non-soft-locked brands are returned."""
    
    rows = [
        {
            "brand_id": 1,
            "brand_name": "Active Brand",
            "flag_soft_lock": False,
            "therapeutic_area": {
                "ta_id": 1,
                "ta_name": "Glaucoma",
                "franchise_id": 1,
                "flag_soft_lock": False
            }
        }
    ]
    
    def fake_execute(query, params=None):
        # Verify the query filters by flag_soft_lock
        assert "WHERE b.flag_soft_lock = FALSE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_brands.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert all(brand["flag_soft_lock"] is False for brand in body["data"])
