import json
import pytest

from src.lambdas.delete_user_role.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - delete_user_role uses pathParameters and queryStringParameters."""
    return {
        "pathParameters": {"user_id": "1", "role_id": "2"},
        "queryStringParameters": {"deassigned_by": "3"},
        "body": None
    }


def test_delete_user_role_success(monkeypatch, base_event):
    """Happy path: user role is deleted successfully"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: DELETE - returns deleted record
        if call_count[0] == 1:
            assert "DELETE FROM user_roles" in query
            assert params == [1, 2]
            return [{"id": 1, "user_id": 1, "role_id": 2}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_user_role.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "User role deleted successfully" in body["message"]
    assert call_count[0] == 2


def test_delete_user_role_missing_user_id(monkeypatch, base_event):
    """If user_id is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when user_id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_user_role.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = {"role_id": "2"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "user_id is required" in body["message"]


def test_delete_user_role_not_found(monkeypatch, base_event):
    """If DELETE returns no rows -> 404."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.delete_user_role.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "User role not found" in body["message"]
