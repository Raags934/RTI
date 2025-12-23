import json

import pytest

from src.lambdas.get_all_ideas.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - get_all_ideas doesn't use any event fields (just logs it)."""
    return {}


def test_get_all_ideas_success(monkeypatch, base_event):
    """Happy path: DB returns a list of ideas."""

    rows = [
        {"idea_id": 1, "research_pathway": "Path 1"},
        {"idea_id": 2, "research_pathway": "Path 2"},
    ]

    def fake_execute(query, params=None):
        assert "SELECT" in query
        # In this lambda, execute_query is called with just query
        assert params is None
        return rows

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.get_all_ideas.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "data" in body
    assert len(body["data"]) == 2


def test_get_all_ideas_db_error(monkeypatch, base_event):
    """If DB raises, it should be handled by handle_error -> 500."""

    def fake_execute(query, params=None):
        raise Exception("DB failure")

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.get_all_ideas.main", fake_execute
    )

    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
