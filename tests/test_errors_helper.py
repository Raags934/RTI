import json

from src.helpers import errors


def test_bad_request_error_and_handle_error():
    err = errors.bad_request_error("Bad input", details={"field": "name"})
    # Ensure custom attributes are set
    assert err.status_code == 400
    assert err.error_message == "Bad input"
    assert err.details == {"field": "name"}

    # Now go through handle_error to get HTTP response
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert body["message"] == "Bad input"


def test_not_found_error_and_handle_error():
    err = errors.not_found_error("Idea not found")
    assert err.status_code == 404

    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 404
    body = json.loads(response["body"])
    assert body["status"] == 404
    assert body["message"] == "Idea not found"


def test_unauthorized_error():
    """Test unauthorized_error function (line 29)."""
    err = errors.unauthorized_error("Access denied")
    assert err.status_code == 401
    assert err.error_message == "Access denied"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 401
    body = json.loads(response["body"])
    assert body["status"] == 401
    assert body["message"] == "Access denied"


def test_unhandled_error_gets_500():
    err = Exception("Something blew up")
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert "Internal server error" in body["message"]
