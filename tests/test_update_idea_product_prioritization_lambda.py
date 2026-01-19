import json
import pytest

from src.lambdas.update_idea_product_prioritization.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_update_idea_product_prioritization_success(monkeypatch):
    """Happy path: PUT /ideas/product-prioritization with valid payload."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 9}]
        elif "UPDATE ideas" in query:
            return [{"idea_id": 1, "status_id": 10, "ranking_brand": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.update_idea_product_prioritization.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "body": json.dumps({
            "ideas": [
                {"idea_id": 1, "ranking_brand": 1}
            ],
            "locked": True,
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200


def test_update_idea_product_prioritization_missing_ideas(monkeypatch):
    """Error when ideas array is missing -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "body": json.dumps({
            "locked": True,
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "ideas array is required" in body["message"]


def test_update_idea_product_prioritization_duplicate_ranking(monkeypatch):
    """Error when duplicate rankings exist -> 400."""
    
    event = {
        "httpMethod": "PUT",
        "body": json.dumps({
            "ideas": [
                {"idea_id": 1, "ranking_brand": 1},
                {"idea_id": 2, "ranking_brand": 1}
            ],
            "locked": True,
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "duplicate ranking" in body["message"].lower()
