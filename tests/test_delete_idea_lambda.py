import json

import pytest

from src.lambdas.delete_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - delete_idea uses pathParameters only (no body required)."""
    return {
        "pathParameters": {"id": "1"},
        "queryStringParameters": None,
    }


def test_delete_idea_success(monkeypatch, base_event):
    """Happy path where UPDATE returns a row."""

    def fake_execute(query, params):
        assert "UPDATE ideas SET flag_soft_lock" in query
        assert params == ["1"]
        return [{"idea_id": 1}]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea delete successfully"


def test_delete_idea_missing_id(monkeypatch, base_event):
    """If id is missing in path and query -> 400."""

    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when id is missing")

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    event = base_event.copy()
    event["pathParameters"] = None
    event["queryStringParameters"] = None

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Idea_id is required" in body["message"]


def test_delete_idea_not_found(monkeypatch, base_event):
    """If UPDATE returns no rows -> 404 via not_found_error."""

    def fake_execute(query, params):
        return []

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]
