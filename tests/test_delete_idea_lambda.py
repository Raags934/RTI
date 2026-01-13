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


def test_delete_idea_with_deleted_by_in_body(monkeypatch, base_event):
    """Test delete_idea with deleted_by in request body for audit tracking."""

    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE ideas query
        if call_count[0] == 1:
            return [{"idea_id": 1}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    event = base_event.copy()
    event["body"] = json.dumps({"deleted_by": 5})

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea delete successfully"
    # Verify that audit log was called
    assert call_count[0] == 2


def test_delete_idea_with_invalid_json_body(monkeypatch, base_event):
    """Test delete_idea with invalid JSON body - should still succeed."""

    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        # First call: UPDATE ideas query
        if call_count[0] == 1:
            return [{"idea_id": 1}]
        # Second call: audit log insert
        else:
            return [{"audit_id": 1}]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    event = base_event.copy()
    event["body"] = "invalid json string"

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    # Should use default user_id of 2 when body parsing fails
    assert body["message"] == "Idea delete successfully"


def test_delete_idea_from_query_string(monkeypatch):
    """Test delete_idea when idea_id comes from query string."""

    def fake_execute(query, params):
        return [{"idea_id": 123}]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    event = {
        "pathParameters": None,
        "queryStringParameters": {"id": "123"},
        "body": None
    }

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea delete successfully"


def test_delete_idea_with_updated_by_fallback(monkeypatch, base_event):
    """Test delete_idea with updated_by instead of deleted_by."""

    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        if call_count[0] == 1:
            return [{"idea_id": 1}]
        else:
            return [{"audit_id": 1}]

    patch_both_execute_functions(
        monkeypatch, "src.lambdas.delete_idea.main", fake_execute
    )

    event = base_event.copy()
    event["body"] = json.dumps({"updated_by": 7})

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea delete successfully"