import json

import pytest

from src.lambdas.get_idea_by_id.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_idea_by_id uses pathParameters and queryStringParameters."""
    return {
        "pathParameters": {"id": "1"},
        "queryStringParameters": None,
    }


def test_get_idea_by_id_success(monkeypatch, base_event):
    """Happy path: idea is found."""

    row = {
        "idea_id": 1,
        "research_pathway": {
            "pathway_id": 1,
            "pathway_name": "Investigator Initiated Trials",
            "description": "IIT pathway",
            "flag_soft_lock": False
        }
    }

    def fake_execute(query, params):
        # Check that the query uses vw_idea view and filters by idea_id
        assert "vw_idea" in query
        assert "idea_id" in query
        assert params == ["1"]
        return [row]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.get_idea_by_id.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["data"]["idea_id"] == 1


def test_get_idea_by_id_missing_id(monkeypatch, base_event):
    """When id is missing from path and query -> 400."""

    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.get_idea_by_id.main", fake_execute
    )

    event = base_event.copy()
    event["pathParameters"] = None
    event["queryStringParameters"] = None

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    # Message comes from bad_request_error in that lambda
    assert "Idea_id is required" in body["message"]


def test_get_idea_by_id_not_found(monkeypatch, base_event):
    """If no rows are returned -> 404 via not_found_error."""

    def fake_execute(query, params):
        return []

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.get_idea_by_id.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]
