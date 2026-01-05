import json

import pytest

from src.lambdas.get_all_ideas.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Event with email query parameter."""
    return {"queryStringParameters": {"email": "test@example.com"}}


def test_get_all_ideas_success(monkeypatch, base_event):
    """Happy path: DB returns a list of ideas."""

    rows = [
        {
            "idea_id": 1,
            "research_pathway": {
                "pathway_id": 1,
                "pathway_name": "Investigator Initiated Trials",
                "description": "IIT pathway",
                "flag_soft_lock": False
            }
        },
        {
            "idea_id": 2,
            "research_pathway": {
                "pathway_id": 2,
                "pathway_name": "Advanced Innovative Trials",
                "description": "AIT pathway",
                "flag_soft_lock": False
            }
        },
    ]

    def fake_execute(query, params=None):
        assert "SELECT" in query
        # Verify email is passed as parameter
        assert params is not None
        assert len(params) == 1
        assert params[0] == "test@example.com"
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


def test_get_all_ideas_missing_email():
    """Should return 400 if email parameter is missing."""
    event = {}  # No pathParameters or queryStringParameters

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "email is required" in body["message"]
