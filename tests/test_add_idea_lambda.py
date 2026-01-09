import json

import pytest

from src.lambdas.add_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    """Simple stand‑in for AWS Lambda context (not actually used in handlers)."""

    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event - add_idea only uses 'body'."""
    return {
        "body": None,
    }


def test_add_idea_success(monkeypatch, base_event):
    """Happy path: valid JSON body, DB returns inserted row."""

    inserted_row = {"idea_id": 42}
    
    # Mock complete idea data from vw_idea view
    complete_idea_data = {
        "idea_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "research_pathway": {
            "pathway_id": 1,
            "pathway_name": "Test Pathway",
            "description": "Test Description",
            "flag_soft_lock": False
        },
        "rti_year": 2030,
        "product_type": "ATP",
        "status": {
            "status_id": 1,
            "status_name": "Draft",
            "pending_with": "User",
            "description": "Draft status"
        },
        "franchise": {
            "franchise_id": 1,
            "franchise_name": "Test Franchise",
            "franchise_code": "TF",
            "description": "Test"
        },
        "brand": {
            "brand_id": 1,
            "brand_name": "Test Brand",
            "description": "Test",
            "ta_id": 1
        },
        "product": {
            "product_id": 1,
            "product_name": "Test Product",
            "product_type": "ATP",
            "description": "Test"
        },
        "therapeutic_area": {
            "ta_id": 1,
            "ta_name": "Test TA",
            "description": "Test",
            "franchise_id": 1
        },
        "origin_request": "Test Request",
        "strategic_rationale": "Test Rationale",
        "monadic_or_comparative": "Comparative",
        "target_aspirational_claim": "Test Claim",
        "research_proposal": "Test Proposal",
        "launch_claim": True,
        "created_by": {
            "user_id": 1,
            "name": "Test User",
            "email": "test@example.com"
        },
        "updated_by": {
            "user_id": 1,
            "name": "Test User",
            "email": "test@example.com"
        }
    }

    def fake_execute(query, params):
        # Handle INSERT query
        if "INSERT INTO ideas" in query:
            assert isinstance(params, list)
            return [inserted_row]
        # Handle SELECT from vw_idea query
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        # Handle workflow activity stage_id lookup
        elif "SELECT ws.stage_id" in query and "FROM workflow_stages ws" in query:
            return [{"stage_id": 1}]
        # Handle workflow activity insert
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        else:
            raise AssertionError(f"Unexpected query: {query}")

    # Patch BOTH execute_query and execute_query_env so test works regardless of which is used
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "pathway_id": 1,
        "rti_year": 2030,
        "product_type": "ATP",
        "product_id": 1,
        "brand_id": 1,
        "ta_id": 1,
        "franchise_id": 1,
        "origin_request": "Test Request",
        "strategic_rationale": "Test Rationale",
        "monadic_or_comparative": "Comparative",
        "target_aspirational_claim": "Test Claim",
        "research_proposal": "Test Proposal",
        "launch_claim": True,
        "status_id": 1,
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())

    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["idea_id"] == complete_idea_data["idea_id"]
    assert body["message"] == "Idea created successfully"


def test_add_idea_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400 from bad_request_error."""

    # DB should never be called in this scenario; guard with failing stub
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")

    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    event = base_event.copy()
    event["body"] = None

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_add_idea_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400 from bad_request_error."""

    event = base_event.copy()
    # Invalid JSON on purpose
    event["body"] = "{invalid-json"

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


def test_add_idea_with_idea_id_update_success(monkeypatch, base_event):
    """Test updating an existing draft idea when idea_id is provided."""

    existing_idea = {"idea_id": 42, "status_id": 1}
    updated_row = {"idea_id": 42, "status_id": 2}
    
    complete_idea_data = {
        "idea_id": 42,
        "status": {
            "status_id": 2,
            "status_name": "Reviewed",
            "pending_with": "Reviewer",
            "description": "Under review"
        },
        "strategic_rationale": "Updated Rationale"
    }

    def fake_execute(query, params):
        # Handle SELECT to check if idea exists
        if "SELECT idea_id, status_id FROM ideas WHERE idea_id" in query:
            return [existing_idea]
        # Handle UPDATE query
        elif "UPDATE ideas" in query:
            return [updated_row]
        # Handle SELECT from vw_idea query
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        # Handle workflow activity stage_id lookup
        elif "SELECT ws.stage_id" in query and "FROM workflow_stages ws" in query:
            return [{"stage_id": 2}]
        # Handle workflow activity insert
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        else:
            raise AssertionError(f"Unexpected query: {query}")

    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "idea_id": 42,
        "status_id": 2,
        "strategic_rationale": "Updated Rationale",
        "updated_by": 1
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())

    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert "data" in body
    assert body["data"]["idea_id"] == 42


def test_add_idea_with_idea_id_not_found(monkeypatch, base_event):
    """Test error when idea_id doesn't exist in database."""

    def fake_execute(query, params):
        # Handle SELECT to check if idea exists - return empty
        if "SELECT idea_id, status_id FROM ideas WHERE idea_id" in query:
            return []
        else:
            raise AssertionError(f"Unexpected query: {query}")

    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "idea_id": 999,
        "status_id": 2,
        "strategic_rationale": "Updated Rationale",
        "updated_by": 1
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())

    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea with id 999 not found" in body["message"]


def test_add_idea_with_comments_success(monkeypatch, base_event):
    """Test creating idea with comment."""

    inserted_row = {"idea_id": 42}
    
    complete_idea_data = {
        "idea_id": 42,
        "status": {
            "status_id": 1,
            "status_name": "Draft"
        }
    }

    def fake_execute(query, params):
        # Handle INSERT into ideas
        if "INSERT INTO ideas" in query:
            return [inserted_row]
        # Handle SELECT from vw_idea query
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        # Handle stage_id lookup (called twice: once for workflow_activity, once for create_comment)
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 1}]
        # Handle workflow activity insert
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        # Handle comment insert
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        else:
            raise AssertionError(f"Unexpected query: {query}")

    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "pathway_id": 1,
        "rti_year": 2030,
        "product_type": "ATP",
        "product_id": 1,
        "brand_id": 1,
        "ta_id": 1,
        "franchise_id": 1,
        "origin_request": "Test Request",
        "strategic_rationale": "Test Rationale",
        "monadic_or_comparative": "Comparative",
        "target_aspirational_claim": "Test Claim",
        "research_proposal": "Test Proposal",
        "launch_claim": True,
        "status_id": 1,
        "created_by": 1,
        "comments": "This is a test comment"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())

    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201


def test_add_idea_update_with_comments_success(monkeypatch, base_event):
    """Test updating idea with comment."""

    existing_idea = {"idea_id": 42, "status_id": 1}
    updated_row = {"idea_id": 42, "status_id": 2}
    
    complete_idea_data = {
        "idea_id": 42,
        "status": {
            "status_id": 2,
            "status_name": "Reviewed"
        }
    }

    def fake_execute(query, params):
        # Handle SELECT to check if idea exists
        if "SELECT idea_id, status_id FROM ideas WHERE idea_id" in query:
            return [existing_idea]
        # Handle UPDATE query
        elif "UPDATE ideas" in query:
            return [updated_row]
        # Handle SELECT from vw_idea query
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        # Handle stage_id lookup (called twice: once for workflow_activity, once for create_comment)
        elif "SELECT ws.stage_id" in query:
            return [{"stage_id": 2}]
        # Handle workflow activity insert
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        # Handle comment insert
        elif "INSERT INTO comments" in query:
            return [{"comment_id": 1}]
        else:
            raise AssertionError(f"Unexpected query: {query}")

    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "idea_id": 42,
        "status_id": 2,
        "strategic_rationale": "Updated Rationale",
        "updated_by": 1,
        "comments": "Moving to review stage"
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())

    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201


def test_add_idea_with_both_execute_functions(monkeypatch, base_event):
    """
    Example: This test demonstrates that patching BOTH functions works.
    Whether you use execute_query or execute_query_env in the lambda, this test will pass.
    """

    inserted_row = {"idea_id": 99}
    
    # Mock complete idea data from vw_idea view
    complete_idea_data = {
        "idea_id": "test-uuid-99",
        "research_pathway": {
            "pathway_id": 1,
            "pathway_name": "Test Pathway",
            "description": "Test Description",
            "flag_soft_lock": False
        },
        "rti_year": 2030,
        "product_type": "ATP",
        "status": {
            "status_id": 1,
            "status_name": "Draft",
            "pending_with": "User",
            "description": "Draft status"
        },
        "franchise": {
            "franchise_id": 1,
            "franchise_name": "Test Franchise",
            "franchise_code": "TF",
            "description": "Test"
        },
        "brand": {
            "brand_id": 1,
            "brand_name": "Test Brand",
            "description": "Test",
            "ta_id": 1
        },
        "product": {
            "product_id": 1,
            "product_name": "Test Product",
            "product_type": "ATP",
            "description": "Test"
        },
        "therapeutic_area": {
            "ta_id": 1,
            "ta_name": "Test TA",
            "description": "Test",
            "franchise_id": 1
        },
        "created_by": {
            "user_id": 1,
            "name": "Test User",
            "email": "test@example.com"
        },
        "updated_by": {
            "user_id": 1,
            "name": "Test User",
            "email": "test@example.com"
        }
    }

    def fake_execute(query, params):
        # Handle INSERT query
        if "INSERT INTO ideas" in query:
            return [inserted_row]
        # Handle SELECT from vw_idea query
        elif "SELECT *" in query and "FROM vw_idea" in query:
            return [complete_idea_data]
        # Handle workflow activity stage_id lookup
        elif "SELECT ws.stage_id" in query and "FROM workflow_stages ws" in query:
            return [{"stage_id": 1}]
        # Handle workflow activity insert
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        else:
            raise AssertionError(f"Unexpected query: {query}")

    # Patch BOTH execute_query and execute_query_env
    patch_both_execute_functions(monkeypatch, "src.lambdas.add_idea.main", fake_execute)

    payload = {
        "pathway_id": 1,
        "rti_year": 2030,
        "product_type": "ATP",
        "product_id": 1,
        "brand_id": 1,
        "ta_id": 1,
        "franchise_id": 1,
        "origin_request": "Test Request",
        "strategic_rationale": "Test Rationale",
        "monadic_or_comparative": "Comparative",
        "target_aspirational_claim": "Test Claim",
        "research_proposal": "Test Proposal",
        "launch_claim": True,
        "status_id": 1,
    }
    event = base_event.copy()
    event["body"] = json.dumps(payload)

    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "data" in body
    assert body["data"]["idea_id"] == complete_idea_data["idea_id"]
