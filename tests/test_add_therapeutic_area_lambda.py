import json
import pytest

from src.lambdas.add_therapeutic_area.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_therapeutic_area only uses 'body'."""
    return {
        "body": None,
    }


def test_add_therapeutic_area_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row with franchise object."""
    
    ta_with_franchise = {
        "ta_id": 1,
        "ta_name": "Glaucoma",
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
        # First call: INSERT into therapeutic_areas, returns ta_id
        if call_count[0] == 1:
            assert "INSERT INTO therapeutic_areas" in query
            assert "RETURNING ta_id" in query
            assert isinstance(params, list)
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
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_therapeutic_area.main", fake_execute)
    
    payload = {"ta_name": "Glaucoma", "franchise_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["ta_id"] == 1
    assert body["data"]["ta_name"] == "Glaucoma"
    assert "franchise" in body["data"]
    assert body["data"]["franchise"]["franchise_id"] == 1
    assert body["data"]["franchise"]["franchise_name"] == "Vision Care"
    assert body["message"] == "Therapeutic area created successfully"
    assert call_count[0] == 3


def test_add_therapeutic_area_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_therapeutic_area.main", fake_execute)
    
    event = base_event.copy()
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_add_therapeutic_area_missing_ta_name(monkeypatch, base_event):
    """Error when ta_name is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when ta_name is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_therapeutic_area.main", fake_execute)
    
    payload = {"franchise_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "ta_name is required" in body["message"]


def test_add_therapeutic_area_missing_franchise_id(monkeypatch, base_event):
    """Error when franchise_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when franchise_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_therapeutic_area.main", fake_execute)
    
    payload = {"ta_name": "Glaucoma"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "franchise_id is required" in body["message"]
