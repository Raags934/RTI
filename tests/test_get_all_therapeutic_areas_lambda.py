import json
import pytest

from src.lambdas.get_all_therapeutic_areas.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_therapeutic_areas doesn't require any parameters."""
    return {}


def test_get_all_therapeutic_areas_success(monkeypatch, base_event):
    """Happy path: DB returns a list of therapeutic areas with nested franchise."""
    
    rows = [
        {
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
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM therapeutic_areas ta" in query
        assert "LEFT JOIN franchises f" in query
        assert "WHERE ta.flag_soft_lock = FALSE" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_therapeutic_areas.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 1
    assert body["data"][0]["ta_name"] == "Glaucoma"
    assert "franchise" in body["data"][0]


def test_get_all_therapeutic_areas_empty_result(monkeypatch, base_event):
    """Test when no therapeutic areas are found - should return empty array."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_therapeutic_areas.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 0
