import json
import pytest

from src.lambdas.study_details.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_study_detail_success(monkeypatch):
    """Happy path: Creates study detail successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "study_id": 1,
            "idea_id": 1,
            "study_type": "Pilot",
            "research_question": "What is the efficacy?",
            "potential_claims": "Claim text",
            "primary_endpoints": "Primary endpoint",
            "secondary_endpoints": "Secondary endpoint",
            "estimated_start_date": "2025-01-15",
            "estimated_csr_date": "2025-06-30",
            "estimated_sample_size": 100,
            "total_estimated_budget": 50000.00,
            "budget_currency": "USD",
            "estimated_spend_plus_1": 10000.00,
            "estimated_spend_plus_2": 20000.00,
            "estimated_spend_plus_3": 20000.00,
            "pos": 75.5,
            "status": "Draft",
            "regions_accepting_submissions": "North America",
            "flag_soft_lock": False,
            "created_by": 2,
            "updated_by": None,
            "created_at": "2025-12-30T12:00:00",
            "updated_at": None
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "Pilot",
            "status": "Draft",
            "research_question": "What is the efficacy?",
            "potential_claims": "Claim text",
            "primary_endpoints": "Primary endpoint",
            "estimated_sample_size": 100,
            "total_estimated_budget": 50000.00,
            "budget_currency": "USD",
            "pos": 75.5,
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail created successfully" in body["message"]
    assert body["data"]["study_type"] == "Pilot"
    assert body["data"]["status"] == "Draft"


def test_create_study_detail_default_status(monkeypatch):
    """Should default status to 'Draft' when not provided"""
    
    def fake_execute(query, params=None):
        return [{
            "study_id": 1,
            "idea_id": 1,
            "status": "Draft",
            "created_by": 2
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201


def test_create_study_detail_missing_idea_id(monkeypatch):
    """Should return 400 when idea_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "study_type": "Pilot",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea_id is required" in body["message"]


def test_create_study_detail_invalid_study_type(monkeypatch):
    """Should return 400 when study_type is invalid"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "InvalidType",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "study_type must be 'Pilot' or 'Study'" in body["message"]


# Test removed: status validation no longer exists - status_id is now hardcoded in backend


def test_get_study_details_by_idea_success(monkeypatch):
    """Happy path: Returns list of study details for an idea"""
    
    rows = [{
        "study_id": 1,
        "idea_id": 1,
        "study_type": "Pilot",
        "research_question": "What is the efficacy?",
        "potential_claims": "Claim text",
        "primary_endpoints": "Primary endpoint",
        "secondary_endpoints": "Secondary endpoint",
        "estimated_start_date": "2025-01-15",
        "estimated_csr_date": "2025-06-30",
        "estimated_sample_size": 100,
        "total_estimated_budget": 50000.00,
        "budget_currency": "USD",
        "estimated_spend_plus_1": 10000.00,
        "estimated_spend_plus_2": 20000.00,
        "estimated_spend_plus_3": 20000.00,
        "pos": 75.5,
        "status": "Open",
        "regions_accepting_submissions": "North America",
        "flag_soft_lock": False,
        "created_at": "2025-12-30T12:00:00",
        "updated_at": None,
        "created_by": {
            "user_id": 2,
            "name": "John Doe",
            "email": "john@example.com"
        },
        "updated_by": {
            "user_id": None,
            "name": None,
            "email": None
        }
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "1"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["data"]) == 1
    assert body["data"][0]["study_type"] == "Pilot"
    assert body["data"][0]["status"] == "Open"
    assert "created_by" in body["data"][0]


def test_get_study_details_missing_idea_id(monkeypatch):
    """Should return 400 when idea_id is missing"""
    event = {
        "httpMethod": "GET",
        "pathParameters": None,
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea_id is required" in body["message"]


def test_update_study_detail_success(monkeypatch):
    """Happy path: Updates study detail successfully"""
    
    def fake_execute(query, params=None):
        return [{
            "study_id": 1,
            "idea_id": 1,
            "study_type": "Study",
            "status": "Open",
            "pos": 80.0,
            "updated_by": 2
        }]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "study_type": "Study",
            "status": "Open",
            "pos": 80.0,
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Study detail updated successfully" in body["message"]
    assert body["data"]["study_type"] == "Study"
    assert body["data"]["status"] == "Open"


def test_update_study_detail_invalid_study_type(monkeypatch):
    """Should return 400 when updating with invalid study_type"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "study_type": "InvalidType"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "study_type must be 'Pilot' or 'Study'" in body["message"]


# Test removed: status validation no longer exists - status_id is now hardcoded in backend


def test_update_study_detail_not_found(monkeypatch):
    """Should return 404 when study detail doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"status": "Open"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Study detail not found" in body["message"]


def test_delete_study_detail_success(monkeypatch):
    """Happy path: Soft deletes study detail successfully"""
    
    def fake_execute(query, params=None):
        return [{"study_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"deleted_by": 2})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Study detail deleted successfully" in body["message"]


def test_delete_study_detail_not_found(monkeypatch):
    """Should return 404 when study detail doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "DELETE",
        "pathParameters": {"id": "999"}
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_missing_study_id_for_update(monkeypatch):
    """Should return 400 when study_id is missing for update"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": None,
        "body": json.dumps({"status": "Open"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Study ID is required" in body["message"]


def test_missing_study_id_for_delete(monkeypatch):
    """Should return 400 when study_id is missing for delete"""
    event = {
        "httpMethod": "DELETE",
        "pathParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Study ID is required" in body["message"]


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "GET",
        "pathParameters": {"id": "1"},
        "queryStringParameters": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500


def test_valid_status_values(monkeypatch):
    """Test all valid status values"""
    valid_statuses = ["Open", "On Hold", "Completed", "Draft"]
    
    for status in valid_statuses:
        def fake_execute(query, params=None):
            return [{
                "study_id": 1,
                "idea_id": 1,
                "status": status,
                "created_by": 2
            }]
        
        patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
        
        event = {
            "httpMethod": "POST",
            "pathParameters": None,
            "body": json.dumps({
                "idea_id": 1,
                "status": status,
                "created_by": 2
            })
        }
        
        response = lambda_handler(event, DummyContext())
        assert response["statusCode"] == 201, f"Failed for status: {status}"


def test_valid_study_type_values(monkeypatch):
    """Test all valid study_type values"""
    valid_types = ["Pilot", "Study"]
    
    for study_type in valid_types:
        def fake_execute(query, params=None):
            return [{
                "study_id": 1,
                "idea_id": 1,
                "study_type": study_type,
                "created_by": 2
            }]
        
        patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
        
        event = {
            "httpMethod": "POST",
            "pathParameters": None,
            "body": json.dumps({
                "idea_id": 1,
                "study_type": study_type,
                "created_by": 2
            })
        }
        
        response = lambda_handler(event, DummyContext())
        assert response["statusCode"] == 201, f"Failed for study_type: {study_type}"


def test_create_study_detail_with_study_id_update(monkeypatch):
    """POST with study_id should update existing record (status 16 -> 17)"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: fetch current study detail
        if call_count[0] == 1:
            return [{
                "study_id": 1,
                "status_id": 16  # Draft status
            }]
        # Second call: update study detail
        elif call_count[0] == 2:
            return [{
                "study_id": 1,
                "idea_id": 1,
                "study_type": "Pilot",
                "status_id": 17,  # Complete status
                "research_question": "Updated question",
                "updated_by": 2
            }]
        # Third call: audit log insert
        elif call_count[0] == 3:
            return [{"audit_id": 1}]
        # Fourth call: workflow activity stage lookup
        elif call_count[0] == 4:
            return [{"stage_id": 3}]
        # Fifth call: workflow activity insert
        else:
            return [{"activity_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details",
        "pathParameters": None,
        "body": json.dumps({
            "study_id": 1,
            "idea_id": 1,
            "study_type": "Pilot",
            "research_question": "Updated question",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail created successfully" in body["message"]
    assert body["data"]["status_id"] == 17


def test_create_study_detail_without_study_id_insert(monkeypatch):
    """POST without study_id should insert new record with status_id=17"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: insert study detail
        if call_count[0] == 1:
            return [{
                "study_id": 2,
                "idea_id": 1,
                "study_type": "Study",
                "status_id": 17,  # Complete status
                "research_question": "New question",
                "created_by": 2
            }]
        # Second call: audit log insert
        elif call_count[0] == 2:
            return [{"audit_id": 1}]
        # Third call: workflow activity stage lookup
        elif call_count[0] == 3:
            return [{"stage_id": 3}]
        # Fourth call: workflow activity insert
        else:
            return [{"activity_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "Study",
            "research_question": "New question",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail created successfully" in body["message"]
    assert body["data"]["status_id"] == 17


def test_create_study_detail_with_comment(monkeypatch):
    """POST with comment should store comment after creating/updating study detail"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: insert study detail
        if call_count[0] == 1:
            return [{
                "study_id": 3,
                "idea_id": 1,
                "status_id": 17,
                "created_by": 2
            }]
        # Second call: audit log insert for study detail
        elif call_count[0] == 2:
            return [{"audit_id": 1}]
        # Third call: workflow activity stage lookup
        elif call_count[0] == 3:
            return [{"stage_id": 3}]
        # Fourth call: workflow activity insert
        elif call_count[0] == 4:
            return [{"activity_id": 1}]
        # Fifth call: comment stage lookup
        elif call_count[0] == 5:
            return [{"stage_id": 3}]
        # Sixth call: comment insert
        elif call_count[0] == 6:
            return [{"comment_id": 43}]
        # Seventh call: audit log for comment
        else:
            return [{"audit_id": 2}]
    
    # Patch execute_query in all modules that use it
    monkeypatch.setattr("src.lambdas.study_details.main.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.audit_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.workflow_activity_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.comment_helper.execute_query", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "study_type": "Pilot",
            "comment": "This is a test comment",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    # Verify that comment was created with all necessary calls
    # Calls: 1=insert study, 2=audit log, 3=stage lookup, 4=workflow activity, 
    #        5=comment stage lookup, 6=comment insert, 7=comment audit
    assert call_count[0] == 7


def test_create_study_detail_update_not_found(monkeypatch):
    """POST with study_id that doesn't exist should return 404"""
    
    def fake_execute(query, params=None):
        # Return empty result for fetch query
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details",
        "pathParameters": None,
        "body": json.dumps({
            "study_id": 999,
            "idea_id": 1,
            "study_type": "Pilot",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Study detail not found" in body["message"]


def test_create_draft_study_detail_success(monkeypatch):
    """POST /study-details/draft should create draft with status_id=16"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: insert draft study detail
        if call_count[0] == 1:
            return [{
                "study_id": 10,
                "idea_id": 5,
                "study_type": "Pilot",
                "status_id": 16,  # Draft status
                "research_question": "Draft question",
                "created_by": 3
            }]
        # Second call: audit log insert
        elif call_count[0] == 2:
            return [{"audit_id": 1}]
        # Third call: workflow activity stage lookup
        elif call_count[0] == 3:
            return [{"stage_id": 2}]
        # Fourth call: workflow activity insert
        else:
            return [{"activity_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details/draft",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 5,
            "study_type": "Pilot",
            "research_question": "Draft question",
            "created_by": 3
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Study detail draft created successfully" in body["message"]
    assert body["data"]["status_id"] == 16


def test_create_draft_study_detail_missing_idea_id(monkeypatch):
    """POST /study-details/draft without idea_id should return 400"""
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details/draft",
        "pathParameters": None,
        "body": json.dumps({
            "study_type": "Pilot",
            "created_by": 3
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Idea_id is required" in body["message"]


def test_create_draft_study_detail_invalid_study_type(monkeypatch):
    """POST /study-details/draft with invalid study_type should return 400"""
    
    event = {
        "httpMethod": "POST",
        "path": "/study-details/draft",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 5,
            "study_type": "InvalidType",
            "created_by": 3
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "study_type must be 'Pilot' or 'Study'" in body["message"]


def test_update_study_detail_need_info_success(monkeypatch):
    """PUT /study-details/{id}/need-info should update both idea and study to need-info status"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: fetch study detail
        if call_count[0] == 1:
            return [{
                "study_id": 1,
                "idea_id": 10,
                "status_id": 17  # Complete status
            }]
        # Second call: fetch idea status
        elif call_count[0] == 2:
            return [{"status_id": 8}]  # Some previous status
        # Third call: update idea status to 7 (Need Info)
        elif call_count[0] == 3:
            return [{"idea_id": 10, "status_id": 7}]
        # Fourth call: audit log for idea
        elif call_count[0] == 4:
            return [{"audit_id": 1}]
        # Fifth call: workflow activity stage lookup for idea
        elif call_count[0] == 5:
            return [{"stage_id": 2}]
        # Sixth call: workflow activity insert for idea
        elif call_count[0] == 6:
            return [{"activity_id": 1}]
        # Seventh call: comment stage lookup for idea
        elif call_count[0] == 7:
            return [{"stage_id": 2}]
        # Eighth call: comment insert for idea
        elif call_count[0] == 8:
            return [{"comment_id": 50}]
        # Ninth call: audit log for comment
        elif call_count[0] == 9:
            return [{"audit_id": 2}]
        # Tenth call: update study detail status to 18 (Need Info)
        elif call_count[0] == 10:
            return [{"study_id": 1, "status_id": 18}]
        # Eleventh call: audit log for study detail
        elif call_count[0] == 11:
            return [{"audit_id": 3}]
        # Twelfth call: workflow activity stage lookup for study detail
        elif call_count[0] == 12:
            return [{"stage_id": 3}]
        # Thirteenth call: workflow activity insert for study detail
        elif call_count[0] == 13:
            return [{"activity_id": 2}]
        # Fourteenth call: comment stage lookup for study detail
        elif call_count[0] == 14:
            return [{"stage_id": 3}]
        # Fifteenth call: comment insert for study detail
        elif call_count[0] == 15:
            return [{"comment_id": 51}]
        # Sixteenth call: audit log for study comment
        else:
            return [{"audit_id": 4}]
    
    # Patch execute_query in all modules that use it
    monkeypatch.setattr("src.lambdas.study_details.main.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.audit_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.workflow_activity_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.comment_helper.execute_query", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "path": "/study-details/1/need-info",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "comment": "Please provide more information",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Study detail marked as needing more information" in body["message"]


def test_update_study_detail_need_info_not_found(monkeypatch):
    """PUT /study-details/{id}/need-info with non-existent study should return 404"""
    
    def fake_execute(query, params=None):
        # Return empty result for fetch query
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.study_details.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "path": "/study-details/999/need-info",
        "pathParameters": {"id": "999"},
        "body": json.dumps({
            "comment": "Please provide more information",
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert "Study detail not found" in body["message"]


def test_update_study_detail_need_info_without_comment(monkeypatch):
    """PUT /study-details/{id}/need-info without comment should still work"""
    
    call_count = [0]
    
    def fake_execute(query, params=None):
        call_count[0] += 1
        # First call: fetch study detail
        if call_count[0] == 1:
            return [{
                "study_id": 1,
                "idea_id": 10,
                "status_id": 17
            }]
        # Second call: fetch idea status
        elif call_count[0] == 2:
            return [{"status_id": 8}]
        # Third call: update idea status
        elif call_count[0] == 3:
            return [{"idea_id": 10, "status_id": 7}]
        # Fourth call: audit log for idea
        elif call_count[0] == 4:
            return [{"audit_id": 1}]
        # Fifth call: workflow activity stage lookup for idea
        elif call_count[0] == 5:
            return [{"stage_id": 2}]
        # Sixth call: workflow activity insert for idea
        elif call_count[0] == 6:
            return [{"activity_id": 1}]
        # Seventh call: update study detail status
        elif call_count[0] == 7:
            return [{"study_id": 1, "status_id": 18}]
        # Eighth call: audit log for study detail
        elif call_count[0] == 8:
            return [{"audit_id": 2}]
        # Ninth call: workflow activity stage lookup for study detail
        elif call_count[0] == 9:
            return [{"stage_id": 3}]
        # Tenth call: workflow activity insert for study detail
        else:
            return [{"activity_id": 2}]
    
    # Patch execute_query in all modules
    monkeypatch.setattr("src.lambdas.study_details.main.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.audit_helper.execute_query", fake_execute)
    monkeypatch.setattr("src.helpers.workflow_activity_helper.execute_query", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "path": "/study-details/1/need-info",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "updated_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "Study detail marked as needing more information" in body["message"]


def test_update_study_detail_need_info_missing_body(monkeypatch):
    """PUT /study-details/{id}/need-info without body should return 400"""
    
    event = {
        "httpMethod": "PUT",
        "path": "/study-details/1/need-info",
        "pathParameters": {"id": "1"},
        "body": None
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Request body is required" in body["message"]


def test_update_study_detail_need_info_invalid_json(monkeypatch):
    """PUT /study-details/{id}/need-info with invalid JSON should return 400"""
    
    event = {
        "httpMethod": "PUT",
        "path": "/study-details/1/need-info",
        "pathParameters": {"id": "1"},
        "body": "invalid json"
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "Invalid JSON" in body["message"]
