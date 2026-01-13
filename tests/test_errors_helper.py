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


def test_forbidden_error():
    """Test forbidden_error function (line 33)."""
    err = errors.forbidden_error("Access forbidden")
    assert err.status_code == 403
    assert err.error_message == "Access forbidden"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 403
    body = json.loads(response["body"])
    assert body["status"] == 403
    assert body["message"] == "Access forbidden"


def test_database_error():
    """Test database_error function (line 37)."""
    err = errors.database_error("Database connection failed")
    assert err.status_code == 500
    assert err.error_message == "Database connection failed"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert body["message"] == "Database connection failed"


def test_email_configuration_error():
    """Test email_configuration_error function (line 43)."""
    err = errors.email_configuration_error("Missing SMTP config")
    assert err.status_code == 500
    assert err.error_message == "Missing SMTP config"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert body["message"] == "Missing SMTP config"


def test_email_authentication_error():
    """Test email_authentication_error function (line 48)."""
    err = errors.email_authentication_error("SMTP auth failed")
    assert err.status_code == 500
    assert err.error_message == "SMTP auth failed"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert body["message"] == "SMTP auth failed"


def test_email_recipient_error():
    """Test email_recipient_error function (line 53)."""
    err = errors.email_recipient_error("Invalid recipient")
    assert err.status_code == 400
    assert err.error_message == "Invalid recipient"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body["status"] == 400
    assert body["message"] == "Invalid recipient"


def test_email_connection_error():
    """Test email_connection_error function (line 58)."""
    err = errors.email_connection_error("SMTP connection failed")
    assert err.status_code == 500
    assert err.error_message == "SMTP connection failed"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert body["message"] == "SMTP connection failed"


def test_email_send_error():
    """Test email_send_error function (line 63)."""
    err = errors.email_send_error("Failed to send")
    assert err.status_code == 500
    assert err.error_message == "Failed to send"
    
    response = errors.handle_error(err, logger=None)
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body["status"] == 500
    assert body["message"] == "Failed to send"