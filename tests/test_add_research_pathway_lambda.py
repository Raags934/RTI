import json
import pytest

from src.lambdas.add_research_pathway.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_research_pathway only uses 'body'."""
    return {
        "body": None,
    }


def test_add_research_pathway_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row."""
    
    inserted_row = {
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
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: INSERT with nested function object
        if call_count[0] == 1:
            assert "INSERT INTO research_pathways" in query or "WITH inserted AS" in query
            return [inserted_row]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_research_pathway.main", fake_execute)
    
    payload = {"pathway_name": "Clinical Trial", "description": "Test pathway", "function_id": 1}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["pathway_id"] == 1
    assert body["data"]["pathway_name"] == "Clinical Trial"
    assert body["message"] == "Research pathway created successfully"
    assert call_count[0] == 2


def test_add_research_pathway_missing_pathway_name(monkeypatch, base_event):
    """Error when pathway_name is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when pathway_name is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_research_pathway.main", fake_execute)
    
    payload = {"description": "Test pathway"}
    event = base_event.copy()
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "pathway_name is required" in body["message"]
