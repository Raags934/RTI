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


def test_create_study_detail_invalid_status(monkeypatch):
    """Should return 400 when status is invalid"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({
            "idea_id": 1,
            "status": "InvalidStatus",
            "created_by": 2
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "status must be one of" in body["message"]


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
        "pathParameters": {"idea_id": "1"},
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


def test_update_study_detail_invalid_status(monkeypatch):
    """Should return 400 when updating with invalid status"""
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({
            "status": "InvalidStatus"
        })
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert "status must be one of" in body["message"]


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
        "pathParameters": {"idea_id": "1"},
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
