import json
import pytest

from src.lambdas.get_all_research_pathways.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_research_pathways doesn't require any parameters."""
    return {}


def test_get_all_research_pathways_success(monkeypatch, base_event):
    """Happy path: DB returns a list of research pathways with nested function."""
    
    rows = [
        {
            "pathway_id": 1,
            "pathway_name": "Clinical Trial",
            "description": "Test pathway",
            "flag_soft_lock": False,
            "created_at": "2024-01-01",
            "function": {
                "function_id": 1,
                "function_name": "HR",
                "function_type": "EVIDENCE_FUNCTION",
                "description": "Health Reform",
                "flag_soft_lock": False
            }
        }
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert "FROM research_pathways rp" in query
        assert "LEFT JOIN functions f" in query
        assert "WHERE rp.flag_soft_lock = False" in query
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_research_pathways.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 1
    assert body["data"][0]["pathway_name"] == "Clinical Trial"
    assert "function" in body["data"][0]


def test_get_all_research_pathways_empty_result(monkeypatch, base_event):
    """Test when no research pathways are found - should return empty array."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.get_all_research_pathways.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 0
