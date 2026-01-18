import json
import pytest

from src.lambdas.get_all_functions.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_functions doesn't require any parameters."""
    return {}


def test_get_all_functions_success(monkeypatch, base_event):
    """Happy path: DB returns a list of functions."""
    
    rows = [
        {
            "function_id": 1,
            "function_type": "Research",
            "function_name": "R&D",
            "description": "Research and Development",
            "flag_soft_lock": False
        },
        {
            "function_id": 2,
            "function_type": "Marketing",
            "function_name": "Marketing",
            "description": "Marketing function",
            "flag_soft_lock": False
        }
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM functions" in query
        assert "WHERE flag_soft_lock = FALSE" in query
        assert "ORDER BY function_id DESC" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_functions.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 2
    assert body["data"][0]["function_name"] == "R&D"
    assert body["data"][1]["function_name"] == "Marketing"


def test_get_all_functions_empty_result(monkeypatch, base_event):
    """Test when no functions are found - should return empty array."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_functions.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 0


def test_get_all_functions_db_error(monkeypatch, base_event):
    """If DB raises, it should be handled by handle_error -> 500."""
    
    def fake_execute(query, params=None):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_functions.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_get_all_functions_filters_soft_locked(monkeypatch, base_event):
    """Verify that only non-soft-locked functions are returned."""
    
    rows = [
        {
            "function_id": 1,
            "function_type": "Research",
            "function_name": "Active Function",
            "description": "Active function",
            "flag_soft_lock": False
        }
    ]
    
    def fake_execute(query, params=None):
        # Verify the query filters by flag_soft_lock
        assert "WHERE flag_soft_lock = FALSE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_functions.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert all(func["flag_soft_lock"] is False for func in body["data"])
