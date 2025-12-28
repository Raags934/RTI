import json
import pytest

from src.lambdas.research_pathways.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_research_pathway_success(monkeypatch):
    """Happy path: Creates research pathway successfully"""
    
    def fake_execute(query, params=None):
        return [{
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
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"pathway_name": "Clinical Trial", "description": "Test pathway", "function_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Research pathway created successfully" in body["message"]


def test_create_research_pathway_missing_name(monkeypatch):
    """Should return 400 when pathway_name is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"description": "Test pathway"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_research_pathways_success(monkeypatch):
    """Happy path: Returns list of research pathways with nested function"""
    
    rows = [{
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
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert "function" in body["data"][0]


def test_update_research_pathway_success(monkeypatch):
    """Happy path: Updates research pathway successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "pathway_id": 1,
            "pathway_name": "Updated Pathway",
            "function": {
                "function_id": 1,
                "function_name": "HR",
                "function_type": "EVIDENCE_FUNCTION",
                "description": "Health Reform",
                "flag_soft_lock": False
            }
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"pathway_name": "Updated Pathway"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_research_pathway_not_found(monkeypatch):
    """Should return 404 when research pathway doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"pathway_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_research_pathway_success(monkeypatch):
    """Happy path: Deletes research pathway successfully"""
    
    def fake_execute(query, params=None):
        return [{"pathway_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.research_pathways.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500
