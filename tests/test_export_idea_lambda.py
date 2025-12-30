import json
import base64
import pytest

from src.lambdas.export_idea.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


@pytest.fixture
def base_event():
    """Event with id in body."""
    return {
        "httpMethod": "POST",
        "body": json.dumps({
            "id": [1, 2]
        })
    }


def test_export_idea_success(monkeypatch, base_event):
    """Happy path: DB returns ideas and Excel file is generated."""
    
    rows = [
        {
            "idea_id": 1,
            "idea_uid": "VC001",
            "rti_year": 2025,
            "product_type": "ATP_RND",
            "therapeutic_area_name": "VC - Contact lens",
            "franchise_name": "Vision Care",
            "brand_name": "Brand A",
            "product_name": "Product A",
            "stage_name": "DRAFT",
            "status_name": "CREATED"
        },
        {
            "idea_id": 2,
            "idea_uid": "VC002",
            "rti_year": 2025,
            "product_type": "TIER_2_3_RND",
            "therapeutic_area_name": "Pharma - Dry Eye and Allergy",
            "franchise_name": "Pharma",
            "brand_name": "Brand B",
            "product_name": "Product B",
            "stage_name": "REVIEW",
            "status_name": "REVIEWED"
        }
    ]
    
    def fake_execute(query, params=None):
        assert "SELECT" in query
        assert params is not None
        assert len(params) == 2
        assert 1 in params
        assert 2 in params
        return rows
    
    patch_both_execute_functions(
        monkeypatch, "src.lambdas.export_idea.main", fake_execute
    )
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    assert response["isBase64Encoded"] is True
    assert "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" in response["headers"]["Content-Type"]
    assert "attachment" in response["headers"]["Content-Disposition"]
    
    # Verify base64 encoded Excel file
    excel_data = base64.b64decode(response["body"])
    assert len(excel_data) > 0


def test_export_idea_empty_results(monkeypatch, base_event):
    """Test with empty results - should still generate Excel file."""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(
        monkeypatch, "src.lambdas.export_idea.main", fake_execute
    )
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 200
    assert response["isBase64Encoded"] is True
    
    # Verify empty Excel file is generated
    excel_data = base64.b64decode(response["body"])
    assert len(excel_data) > 0


def test_export_idea_missing_body():
    """Should return 400 if body is missing."""
    event = {"httpMethod": "POST"}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "Request body is required" in body["message"]


def test_export_idea_missing_id():
    """Should return 400 if id is missing."""
    event = {
        "httpMethod": "POST",
        "body": json.dumps({})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "id" in body["message"].lower()


def test_export_idea_empty_id():
    """Should return 400 if id is empty."""
    event = {
        "httpMethod": "POST",
        "body": json.dumps({"id": []})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400


def test_export_idea_invalid_id():
    """Should return 400 if id contains non-integer values."""
    event = {
        "httpMethod": "POST",
        "body": json.dumps({"id": ["invalid", 2]})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "integer" in body["message"].lower()


def test_export_idea_invalid_method():
    """Should return 400 if method is not POST."""
    event = {
        "httpMethod": "GET",
        "body": json.dumps({"id": [1]})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert "not allowed" in body["message"].lower()


def test_export_idea_db_error(monkeypatch, base_event):
    """If DB raises, it should be handled by handle_error -> 500."""
    
    def fake_execute(query, params=None):
        raise Exception("DB failure")
    
    patch_both_execute_functions(
        monkeypatch, "src.lambdas.export_idea.main", fake_execute
    )
    
    response = lambda_handler(base_event, DummyContext())
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]

