import json

import pytest

from src.lambdas.idea_workflow.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    """Simple stand-in for AWS Lambda context (not actually used in handlers)."""
    function_name = "test"


@pytest.fixture
def base_event():
    """Minimal event structure for idea_workflow."""
    return {
        "httpMethod": None,
        "path": None,
        "pathParameters": None,
        "body": None,
    }


# ============================================
# CREATE DRAFT IDEA TESTS
# ============================================
def test_create_draft_idea_success(monkeypatch, base_event):
    """Happy path: POST /ideas/draft with valid payload."""
    
    inserted_row = {"idea_id": 1}
    
    # Complete idea data from vw_idea
    complete_idea_data = {
        "idea_id": 1,
        "rti_year": 2030,
        "product_type": "ATP",
        "research_pathway": {
            "pathway_id": 1,
            "pathway_name": "Test Pathway",
            "description": "Test Description",
            "flag_soft_lock": False
        },
        "status": {
            "status_id": 1,
            "status_name": "Draft",
            "pending_with": "Submitter",
            "description": "Draft Status"
        },
        "franchise": {
            "franchise_id": 1,
            "franchise_name": "Test Franchise",
            "franchise_code": "TF",
            "flag_soft_lock": False
        },
        "brand": {
            "brand_id": 1,
            "brand_name": "Test Brand",
            "flag_soft_lock": False,
            "ta_id": 1
        },
        "product": {
            "product_id": 1,
            "product_name": "Test Product",
            "product_type": "ATP",
            "flag_soft_lock": False
        },
        "therapeutic_area": {
            "ta_id": 1,
            "ta_name": "Test TA",
            "flag_soft_lock": False,
            "franchise_id": 1
        }
    }
    
    def fake_execute(query, params):
        if "INSERT INTO ideas" in query:
            assert isinstance(params, list)
            return [inserted_row]
        elif "SELECT *" in query and "FROM vw_idea" in query:
            # Return complete idea data
            return [complete_idea_data]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    # Mock notification helper module to avoid actual email sending
    def fake_send_notification(*args, **kwargs):
        pass
    
    monkeypatch.setattr("src.helpers.notification_helper.send_notification_email", fake_send_notification)
    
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
        "created_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "POST"
    event["path"] = "/ideas/draft"
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert body["status"] == 201
    assert body["message"] == "Draft idea created successfully"
    assert "data" in body
    assert body["data"]["idea_id"] == 1
    assert body["data"]["research_pathway"]["pathway_id"] == 1
    assert body["data"]["status"]["status_id"] == 1


def test_create_draft_idea_missing_body(monkeypatch, base_event):
    """Error when body is missing -> 400."""
    
    def fake_execute(query, params):
        raise AssertionError("execute_query should not be called when body is missing")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    event = base_event.copy()
    event["httpMethod"] = "POST"
    event["path"] = "/ideas/draft"
    event["body"] = None
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_create_draft_idea_invalid_json(monkeypatch, base_event):
    """Error when body is not valid JSON -> 400."""
    
    event = base_event.copy()
    event["httpMethod"] = "POST"
    event["path"] = "/ideas/draft"
    event["body"] = "{invalid-json"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Invalid JSON body" in body["message"]


# ============================================
# UPDATE IDEA REVIEWED TESTS
# ============================================
def test_update_idea_reviewed_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/reviewed with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 6}
    
    call_count = {"count": 0}
    
    def fake_execute(query, params):
        call_count["count"] += 1
        
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 5}]
        elif "UPDATE ideas" in query:
            # Update idea
            assert "status_id" in query
            return [updated_row]
        elif "SELECT ws.stage_id" in query:
            # Lookup stage_id for comment
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            # Insert comment
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            # Audit log calls
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            # Workflow activity log
            return [{"activity_id": 1}]
        else:
            return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "comment": "Looks good!",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/reviewed"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"  # pathParameters returns strings
    assert body["message"] == "Idea reviewed successfully"


# Test removed: status_id is now hardcoded in backend, no longer required in request


def test_update_idea_reviewed_not_found(monkeypatch, base_event):
    """Error when idea not found -> 404."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 5}]
        elif "UPDATE ideas" in query:
            return []  # No rows updated
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/999/reviewed"
    event["pathParameters"] = {"id": "999"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]


# ============================================
# UPDATE IDEA ASSESSED TESTS
# ============================================
def test_update_idea_assessed_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/assessed with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 7, "pos": 75.5, "pos_reasons": "Good potential"}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 6}]
        elif "UPDATE ideas" in query:
            assert "status_id" in query
            assert "pos" in query
            assert "pos_reasons" in query
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "pos": 75.5,
        "pos_reasons": "Good potential",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/assessed"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"  # pathParameters returns strings
    assert body["message"] == "Idea assessed successfully"


def test_update_idea_assessed_missing_required_fields(monkeypatch, base_event):
    """Error when required fields are missing -> 400."""
    
    # Missing pos and pos_reasons
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/assessed"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400


# ============================================
# UPDATE IDEA HARMONIZATION TESTS
# ============================================
def test_update_idea_harmonization_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/harmonization with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 10}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 7}]
        elif "UPDATE ideas" in query:
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/harmonization"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea harmonization completed successfully"


# ============================================
# UPDATE IDEA DATA CHECKER TESTS
# ============================================
def test_update_idea_data_checker_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/data-checker with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 11}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 10}]
        elif "UPDATE ideas" in query:
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/data-checker"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Data checker completed successfully"


# ============================================
# UPDATE IDEA PRODUCT PRIORITIZATION TESTS
# ============================================
def test_update_idea_product_prioritization_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/product-prioritization with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 12, "ranking_brand": 2}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 11}]
        elif "UPDATE ideas" in query:
            assert "ranking_brand" in query
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_brand": 2
            }
        ],
        "updated_by": 1,
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/product-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Product prioritization completed successfully"
    assert "idea_id" not in body


def test_update_idea_product_prioritization_missing_ranking(monkeypatch, base_event):
    """Error when ideas array is missing -> 400."""
    
    payload = {
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/product-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "ideas array is required" in body["message"]


def test_update_idea_product_prioritization_missing_locked(monkeypatch, base_event):
    """Error when locked field is missing -> 400."""
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_brand": 2
            }
        ],
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/product-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "locked field is required" in body["message"]


def test_update_idea_product_prioritization_duplicate_ranking(monkeypatch, base_event):
    """Error when duplicate rankings exist -> 400."""
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_brand": 2
            },
            {
                "idea_id": 2,
                "ranking_brand": 2
            }
        ],
        "updated_by": 1,
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/product-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Duplicate ranking found" in body["message"]


def test_update_idea_product_prioritization_locked_false(monkeypatch, base_event):
    """Test when locked is false - should return 'updated successfully' message."""
    
    updated_row = {"idea_id": 1, "status_id": 11, "ranking_brand": 2}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 11}]
        elif "UPDATE ideas" in query:
            assert "ranking_brand" in query
            # When locked is False, status should NOT be updated
            assert "status_id" not in query or params[0] == 11
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_brand": 2
            }
        ],
        "updated_by": 1,
        "locked": False
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/product-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Product prioritization updated successfully"
    assert "idea_id" not in body


# ============================================
# UPDATE IDEA TA PRIORITIZATION TESTS
# ============================================
def test_update_idea_ta_prioritization_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/ta-prioritization with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 13, "ranking_franchise": 3}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 12}]
        elif "UPDATE ideas" in query:
            assert "ranking_franchise" in query
            assert "status_id" in query
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_franchise": 3
            }
        ],
        "updated_by": 1,
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/ta-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "TA prioritization completed successfully"
    assert "idea_id" not in body


def test_update_idea_ta_prioritization_missing_ranking_franchise(monkeypatch, base_event):
    """Error when ideas array is missing -> 400."""
    
    payload = {
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/ta-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "ideas array is required" in body["message"]


def test_update_idea_ta_prioritization_missing_locked(monkeypatch, base_event):
    """Error when locked field is missing -> 400."""
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_franchise": 3
            }
        ],
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/ta-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "locked field is required" in body["message"]


def test_update_idea_ta_prioritization_duplicate_ranking(monkeypatch, base_event):
    """Error when duplicate rankings exist -> 400."""
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_franchise": 3
            },
            {
                "idea_id": 2,
                "ranking_franchise": 3
            }
        ],
        "updated_by": 1,
        "locked": True
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/ta-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Duplicate ranking found" in body["message"]


def test_update_idea_ta_prioritization_locked_false(monkeypatch, base_event):
    """Test when locked is false - should return 'updated successfully' message."""
    
    updated_row = {"idea_id": 1, "status_id": 12, "ranking_franchise": 3}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 12}]
        elif "UPDATE ideas" in query:
            assert "ranking_franchise" in query
            # When locked is False, status should NOT be updated
            assert "status_id" not in query or params[0] == 12
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "ideas": [
            {
                "idea_id": 1,
                "ranking_franchise": 3
            }
        ],
        "updated_by": 1,
        "locked": False
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/ta-prioritization"
    event["pathParameters"] = {}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "TA prioritization updated successfully"
    assert "idea_id" not in body


# ============================================
# UPDATE IDEA FUNDING TESTS
# ============================================
def test_update_idea_funding_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/funding with valid payload."""
    
    lookup_row = {"value_code": "INTERNAL"}
    updated_row = {"idea_id": 1, "funding_source": "INTERNAL", "status_id": 14}
    
    call_count = {"count": 0}
    
    def fake_execute(query, params):
        call_count["count"] += 1
        
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 13}]
        elif "SELECT value_code" in query:
            # First call: lookup value_code
            return [lookup_row]
        elif "UPDATE ideas" in query:
            # Second call: update idea
            assert "funding_source" in query
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "value_id": 1,
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/funding"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["message"] == "Idea funding updated successfully"


def test_update_idea_funding_value_not_found(monkeypatch, base_event):
    """Error when value_id not found in dropdown_values -> 404."""
    
    def fake_execute(query, params):
        if "SELECT value_code" in query:
            return []  # Value not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "value_id": 999,
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/funding"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Dropdown value not found" in body["message"]


# ============================================
# UPDATE IDEA NON-FUNDING TESTS
# ============================================
def test_update_idea_non_funding_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/non-funding with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 15}  # STATUS_NOT_FUNDED
    
    call_count = [0]
    
    def fake_execute(query, params):
        call_count[0] += 1
        
        # First call: Fetch current status
        if call_count[0] == 1:
            return [{"status_id": 13}]
        # Second call: Update idea
        elif call_count[0] == 2:
            return [updated_row]
        # Third call: audit log
        elif call_count[0] == 3:
            return [{"audit_id": 1}]
        # Fourth call: workflow activity stage lookup
        elif call_count[0] == 4:
            return [{"stage_id": 5}]
        # Fifth call: workflow activity insert
        elif call_count[0] == 5:
            return [{"activity_id": 1}]
        # Sixth call: comment stage lookup
        elif call_count[0] == 6:
            return [{"stage_id": 5}]
        # Seventh call: comment insert
        elif call_count[0] == 7:
            return [{"comment_id": 1}]
        # Eighth call: comment audit log
        else:
            return [{"audit_id": 2}]
    
    # Patch all modules
    monkeypatch.setattr("src.lambdas.idea_workflow.main.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.audit_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.workflow_activity_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.comment_helper.execute_query", fake_execute)
    
    payload = {
        "comment": "Not proceeding with funding",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/non-funding"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "Idea marked as not funded" in body["message"]


def test_update_idea_non_funding_not_found(monkeypatch, base_event):
    """Error when idea not found -> 404."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            return [{"status_id": 13}]
        elif "UPDATE ideas" in query:
            return []  # Idea not found
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/999/non-funding"
    event["pathParameters"] = {"id": "999"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]


# ============================================
# ERROR HANDLING TESTS
# ============================================
def test_invalid_http_method(monkeypatch, base_event):
    """Error when HTTP method is not supported -> 400."""
    
    event = base_event.copy()
    event["httpMethod"] = "GET"
    event["path"] = "/ideas/draft"
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "not allowed" in body["message"]


def test_unknown_workflow_path(monkeypatch, base_event):
    """Error when workflow path is unknown -> 400."""
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/unknown-operation"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps({"updated_by": 1})
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Unknown workflow path" in body["message"]


# ============================================
# UPDATE IDEA NEED-INFO TESTS
# ============================================
def test_update_idea_need_info_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/need-info with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 3}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 6}]
        elif "UPDATE ideas" in query:
            assert "status_id" in query
            return [updated_row]
        elif "SELECT ws.stage_id" in query:
            # Lookup stage_id for comment
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            # Insert comment
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "comment": "Need more information about the research proposal",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/need-info"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"
    assert body["message"] == "Idea marked as needing more information"


# Test removed: status_id is now hardcoded in backend, no longer required in request


# ============================================
# UPDATE IDEA ABANDON TESTS
# ============================================
def test_update_idea_abandon_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/abandon with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 4}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 3}]
        elif "UPDATE ideas" in query:
            assert "status_id" in query
            return [updated_row]
        elif "SELECT ws.stage_id" in query:
            # Lookup stage_id for comment
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            # Insert comment
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "comment": "Project abandoned due to budget constraints",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/abandon"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"
    assert body["message"] == "Idea abandoned successfully"


def test_update_idea_abandon_not_found(monkeypatch, base_event):
    """Error when idea not found -> 404."""
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 3}]
        elif "UPDATE ideas" in query:
            return []  # No rows updated
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/999/abandon"
    event["pathParameters"] = {"id": "999"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert "Idea not found" in body["message"]


# ============================================
# UPDATE IDEA RESET TESTS
# ============================================
def test_update_idea_reset_success(monkeypatch, base_event):
    """Happy path: PUT /ideas/{id}/reset with valid payload."""
    
    updated_row = {"idea_id": 1, "status_id": 2}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 5}]
        elif "UPDATE ideas" in query:
            assert "status_id" in query
            return [updated_row]
        elif "SELECT ws.stage_id" in query:
            # Lookup stage_id for comment
            return [{"stage_id": 1}]
        elif "INSERT INTO comments" in query:
            # Insert comment
            return [{"comment_id": 1}]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "comment": "Reset to draft for revisions",
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/reset"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"
    assert body["message"] == "Idea reset successfully"


def test_update_idea_reset_without_comment(monkeypatch, base_event):
    """Test reset without comment (comment is optional)."""
    
    updated_row = {"idea_id": 1, "status_id": 2}
    
    def fake_execute(query, params):
        if "SELECT status_id FROM ideas" in query:
            # Fetch current status before update
            return [{"status_id": 5}]
        elif "UPDATE ideas" in query:
            assert "status_id" in query
            return [updated_row]
        elif "INSERT INTO audit_log" in query:
            return [{"audit_id": 1}]
        elif "INSERT INTO workflow_activity" in query:
            return [{"activity_id": 1}]
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.idea_workflow.main", fake_execute)
    
    payload = {
        "updated_by": 1
    }
    
    event = base_event.copy()
    event["httpMethod"] = "PUT"
    event["path"] = "/ideas/1/reset"
    event["pathParameters"] = {"id": "1"}
    event["body"] = json.dumps(payload)
    
    response = lambda_handler(event, DummyContext())
    
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == "1"
    assert body["message"] == "Idea reset successfully"

