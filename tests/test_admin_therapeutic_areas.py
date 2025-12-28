import json
import pytest

from src.lambdas.therapeutic_areas.main import lambda_handler
from tests.conftest import patch_both_execute_functions


class DummyContext:
    function_name = "test"


def test_create_therapeutic_area_success(monkeypatch):
    """Happy path: Creates therapeutic area successfully"""
    
    def fake_execute(query, params=None):
        return [{"ta_id": 1, "ta_name": "Glaucoma", "flag_soft_lock": False, "franchise_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"ta_name": "Glaucoma", "franchise_id": 1})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 201
    body = json.loads(response["body"])
    assert "Therapeutic area created successfully" in body["message"]


def test_create_therapeutic_area_missing_franchise_id(monkeypatch):
    """Should return 400 when franchise_id is missing"""
    event = {
        "httpMethod": "POST",
        "pathParameters": None,
        "body": json.dumps({"ta_name": "Glaucoma"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 400


def test_get_all_therapeutic_areas_success(monkeypatch):
    """Happy path: Returns list of therapeutic areas with nested franchise"""
    
    rows = [{
        "ta_id": 1, 
        "ta_name": "Glaucoma",
        "flag_soft_lock": False,
        "franchise": {"franchise_id": 1, "franchise_name": "Vision Care", "franchise_code": "VC", "flag_soft_lock": False}
    }]
    
    def fake_execute(query, params=None):
        return rows
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert "franchise" in body["data"][0]


def test_update_therapeutic_area_success(monkeypatch):
    """Happy path: Updates therapeutic area successfully"""
    
    def fake_execute(query, params=None):
        return [{"ta_id": 1, "ta_name": "Updated TA"}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "1"},
        "body": json.dumps({"ta_name": "Updated TA"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_update_therapeutic_area_not_found(monkeypatch):
    """Should return 404 when therapeutic area doesn't exist"""
    
    def fake_execute(query, params=None):
        return []
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {
        "httpMethod": "PUT",
        "pathParameters": {"id": "999"},
        "body": json.dumps({"ta_name": "Updated"})
    }
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 404


def test_delete_therapeutic_area_success(monkeypatch):
    """Happy path: Deletes therapeutic area successfully"""
    
    def fake_execute(query, params=None):
        return [{"ta_id": 1}]
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {"httpMethod": "DELETE", "pathParameters": {"id": "1"}, "body": json.dumps({"flag_soft_lock": True})}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 200


def test_db_error(monkeypatch):
    """Should return 500 on database error"""
    
    def fake_execute(query, params=None):
        raise Exception("DB error")
    
    patch_both_execute_functions(monkeypatch, "src.lambdas.therapeutic_areas.main", fake_execute)
    
    event = {"httpMethod": "GET", "pathParameters": None}
    
    response = lambda_handler(event, DummyContext())
    assert response["statusCode"] == 500

