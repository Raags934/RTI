import json
import pytest

from src.lambdas.update_therapeutic_area.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_therapeutic_area uses pathParameters and body."""
    return {
        "pathParameters": {"id": "1"},
        "body": json.dumps({"ta_name": "Updated TA"})
    }


def test_update_therapeutic_area_success(monkeypatch, base_event):
    """Happy path: therapeutic area is updated and returned with franchise object."""
    
    ta_with_franchise = {
        "ta_id": 1,
        "ta_name": "Updated TA",
        "flag_soft_lock": False,
        "franchise": {
            "franchise_id": 1,
            "franchise_name": "Vision Care",
            "franchise_code": "VC",
            "flag_soft_lock": False
        }
    }
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE therapeutic_areas, returns ta_id
        if call_count[0] == 1:
            assert "UPDATE therapeutic_areas" in query
            assert "RETURNING ta_id" in query
            return [{"ta_id": 1}]
        # Second call: SELECT with JOIN to get therapeutic area with franchise
        elif call_count[0] == 2:
            assert "SELECT" in query
            assert "json_build_object" in query
            assert "LEFT JOIN franchises" in query
            return [ta_with_franchise]
        # Third call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_therapeutic_area.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["ta_id"] == 1
    assert body["data"]["ta_name"] == "Updated TA"
    assert "franchise" in body["data"]
    assert body["data"]["franchise"]["franchise_id"] == 1
    assert body["data"]["franchise"]["franchise_name"] == "Vision Care"
    assert body["message"] == "Therapeutic area updated successfully"


def test_update_therapeutic_area_missing_id(monkeypatch, base_event):
    """If id missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_therapeutic_area.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Therapeutic area ID is required" in body["message"]


def test_update_therapeutic_area_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_therapeutic_area.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Therapeutic area not found" in body["message"]
