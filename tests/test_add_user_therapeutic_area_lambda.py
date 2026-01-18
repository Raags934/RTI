import json
import pytest

from src.lambdas.add_user_therapeutic_area.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_user_therapeutic_area only uses 'body'."""
    return {
        "body": None,
    }


def test_add_user_therapeutic_area_success(monkeypatch, base_event):
    """Happy path: Creates user therapeutic area successfully"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: SELECT to check existence
        if call_count[0] == 1:
            assert "SELECT * FROM user_therapeutic_areas" in query
            return []
        # Second call: INSERT RETURNING
        elif call_count[0] == 2:
            assert "INSERT INTO user_therapeutic_areas" in query
            return [{"id": 1, "user_id": 5, "ta_id": 1, "assigned_by": 2}]
        # Third call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_user_therapeutic_area.main", fake_execute)
    
    payload = {"user_id": 5, "ta_id": 1, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "User therapeutic area created successfully" in body["message"]
    assert body["data"]["user_id"] == 5
    assert body["data"]["ta_id"] == 1
    assert call_count[0] == 3


def test_add_user_therapeutic_area_missing_user_id(monkeypatch, base_event):
    """Should return 400 when user_id is missing"""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when user_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_user_therapeutic_area.main", fake_execute)
    
    payload = {"ta_id": 1, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_add_user_therapeutic_area_already_exists(monkeypatch, base_event):
    """Should return 400 when user therapeutic area already exists"""
    
    def fake_execute(query, params=None):
        if "SELECT * FROM user_therapeutic_areas" in query:
            return [{"user_id": 5, "ta_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_user_therapeutic_area.main", fake_execute)
    
    payload = {"user_id": 5, "ta_id": 1, "assigned_by": 2}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "User therapeutic area already exists" in body["message"]
