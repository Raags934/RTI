import json

import pytest

from src.lambdas.update_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - update_idea uses pathParameters, queryStringParameters, and body."""
    return {
        "pathParameters": {"id": "4"},
        "queryStringParameters": None,
        "body": json.dumps(
            {
                "target_aspirational_claim": "Comfort for 20 hours",
                "updated_by": 1,
            }
        ),
    }


def test_update_idea_success(monkeypatch, base_event):
    """Happy path: idea is updated and returned."""

    row = {"idea_id": 4}

    def fake_execute(query, params):
        assert "UPDATE ideas" in query
        # Params are all body values + idea_id at the end
        assert params[-1] == "4"
        return [row]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.update_idea.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == 4
    assert body["message"] == "idea updated successfully"


def test_update_idea_missing_id(monkeypatch, base_event):
    """If id missing in both path and query -> 400."""

    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.update_idea.main", fake_execute
    )

    event = base_event.copy()
    event["pathParameters"] = None
    event["queryStringParameters"] = None

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Idea_id is required" in body["message"]


def test_update_idea_missing_body(monkeypatch, base_event):
    """If body is missing -> 400."""

    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.update_idea.main", fake_execute
    )

    event = base_event.copy()
    event["body"] = None

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is requireed" in body["message"]


def test_update_idea_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404 via not_found_error."""

    def fake_execute(query, params):
        return []

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.update_idea.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]
