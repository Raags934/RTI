import json
import base64
import pytest

from src.helpers.http import ok_response, binary_response


def test_ok_response_with_all_parameters():
    """Test ok_response with all parameters provided"""
    response = ok_response(
        idea_id=123,
        data={"test": "value"},
        message="Success",
        status_code=200,
        method="POST"
    )
    
    assert response["statusCode"] == 200
    assert "Access-Control-Allow-Origin" in response["headers"]
    assert "Access-Control-Allow-Methods" in response["headers"]
    assert response["headers"]["Access-Control-Allow-Methods"] == "POST,OPTIONS"
    
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert body["idea_id"] == 123
    assert body["data"] == {"test": "value"}
    assert body["message"] == "Success"


def test_ok_response_without_method():
    """Test ok_response without method - should fallback to all methods"""
    response = ok_response(
        data={"test": "value"},
        status_code=200
    )
    
    assert response["statusCode"] == 200
    assert response["headers"]["Access-Control-Allow-Methods"] == "GET,POST,PUT,DELETE,OPTIONS"
    
    body = json.loads(response["body"])
    assert body["status"] == 200
    assert "idea_id" not in body


def test_ok_response_with_only_message():
    """Test ok_response with only message"""
    response = ok_response(
        message="Operation completed",
        status_code=204,
        method="DELETE"
    )
    
    assert response["statusCode"] == 204
    body = json.loads(response["body"])
    assert body["message"] == "Operation completed"
    assert "data" not in body
    assert "idea_id" not in body


def test_binary_response_with_filename():
    """Test binary_response with filename"""
    file_bytes = b"test file content"
    response = binary_response(
        file_bytes=file_bytes,
        content_type="application/pdf",
        filename="test.pdf",
        status_code=200,
        method="POST"
    )
    
    assert response["statusCode"] == 200
    assert response["isBase64Encoded"] is True
    assert response["headers"]["Content-Type"] == "application/pdf"
    assert response["headers"]["Content-Disposition"] == 'attachment; filename="test.pdf"'
    assert response["headers"]["Access-Control-Allow-Methods"] == "POST,OPTIONS"
    
    # Verify base64 encoding
    decoded = base64.b64decode(response["body"])
    assert decoded == file_bytes


def test_binary_response_without_filename():
    """Test binary_response without filename"""
    file_bytes = b"test content"
    response = binary_response(
        file_bytes=file_bytes,
        content_type="image/png",
        status_code=200
    )
    
    assert response["statusCode"] == 200
    assert "Content-Disposition" not in response["headers"]
    assert response["headers"]["Content-Type"] == "image/png"
    assert response["headers"]["Access-Control-Allow-Methods"] == "GET,POST,PUT,DELETE,OPTIONS"


def test_binary_response_with_additional_headers():
    """Test binary_response with additional headers"""
    file_bytes = b"excel content"
    additional = {"X-Custom-Header": "CustomValue"}
    
    response = binary_response(
        file_bytes=file_bytes,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="export.xlsx",
        method="GET",
        additional_headers=additional
    )
    
    assert response["statusCode"] == 200
    assert response["headers"]["X-Custom-Header"] == "CustomValue"
    assert response["headers"]["Access-Control-Allow-Methods"] == "GET,OPTIONS"


def test_ok_response_with_datetime_serialization():
    """Test ok_response with datetime object (tests default=str)"""
    from datetime import datetime
    
    response = ok_response(
        data={"created_at": datetime(2025, 1, 15, 10, 30, 0)},
        status_code=200,
        method="GET"
    )
    
    body = json.loads(response["body"])
    assert "2025-01-15" in body["data"]["created_at"]
