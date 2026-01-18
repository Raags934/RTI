import json
import pytest

from src.lambdas.get_all_franchises.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_franchises doesn't need any parameters."""
    return {}


def test_get_all_franchises_success(monkeypatch, base_event):
    """Happy path: Returns list of franchises."""
    
    rows = [
        {"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False},
        {"franchise_id": 2, "franchise_name": "Neuroscience", "franchise_code": "NS", "flag_soft_lock": False}
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM franchises" in query
        assert "WHERE flag_soft_lock = FALSE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_franchises.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 2
    assert body["data"][0]["franchise_name"] == "Vision Care"
    assert body["data"][1]["franchise_name"] == "Neuroscience"


def test_get_all_franchises_empty(monkeypatch, base_event):
    """Should return empty list when no franchises exist."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_franchises.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"] == []


def test_get_all_franchises_db_error(monkeypatch, base_event):
    """Database error should return 500."""
    
    def fake_execute(query, params=None):
        raise Exception("Database connection failed")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_franchises.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]


def test_get_all_franchises_returns_only_active(monkeypatch, base_event):
    """Should only return franchises where flag_soft_lock is FALSE."""
    
    rows = [
        {"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False}
    ]
    
    def fake_execute(query, params=None):
        # Verify the query filters by flag_soft_lock
        assert "flag_soft_lock = FALSE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_franchises.main", fake_execute)
    
    event = base_event.copy()
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert body["data"][0]["flag_soft_lock"] == False
