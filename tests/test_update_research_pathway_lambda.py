import json
import pytest

from src.lambdas.update_research_pathway.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_research_pathway uses pathParameters and body."""
    return {
        "pathParameters": {"id": "1"},
        "body": json.dumps({"pathway_name": "Updated Pathway"})
    }


def test_update_research_pathway_success(monkeypatch, base_event):
    """Happy path: research pathway is updated and returned."""
    
    updated_row = {
        "pathway_id": 1,
        "pathway_name": "Updated Pathway",
        "description": "Updated description",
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
        if "UPDATE research_pathways" in query or "WITH updated AS" in query:
            return [updated_row]
        else:
            return [{"audit_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_research_pathway.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["pathway_id"] == 1
    assert body["data"]["pathway_name"] == "Updated Pathway"
    assert body["message"] == "Research pathway updated successfully"


def test_update_research_pathway_missing_id(monkeypatch, base_event):
    """If id missing in path -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_research_pathway.main", fake_execute)
    
    event = base_event.copy()
    event["pathParameters"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Research pathway ID is required" in body["message"]


def test_update_research_pathway_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404."""
    
    def fake_execute(query, params):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_research_pathway.main", fake_execute)
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Research pathway not found" in body["message"]
