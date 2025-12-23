import json
import logging
from typing import Any, Optional

DEFAULT_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
}


def _make_error(status_code: int, message: str, details: Any = None) -> Exception:
    """Attach HTTP-friendly attributes to a plain Exception."""
    err = Exception(message)
    err.status_code = status_code  
    err.error_message = message    
    err.details = details
    return err


def bad_request_error(message: str, details: Any = None) -> Exception:
    return _make_error(400, message, details)


def not_found_error(message: str = "Not found", details: Any = None) -> Exception:
    return _make_error(404, message, details)


def unauthorized_error(message: str = "Unauthorized", details: Any = None) -> Exception:
    return _make_error(401, message, details)


def forbidden_error(message: str = "Forbidden", details: Any = None) -> Exception:
    return _make_error(403, message, details)


def database_error(message: str = "Database operation failed", details: Any = None) -> Exception:
    return _make_error(500, message, details)


def error_response(status_code: int, message: str):
    body = {
        "status":status_code,
        "message":message
    }
    return {
        "statusCode": status_code,
        "headers": DEFAULT_HEADERS,
        "body": json.dumps(body),
    }


def handle_error(err: Exception, logger: Optional[logging.Logger]):
    """Convert exceptions to HTTP responses without leaking stack traces."""
    log = logger or logging.getLogger(__name__)

    if hasattr(err, "status_code"):
        status = getattr(err, "status_code", 500)
        message = getattr(err, "error_message", str(err))
        log.warning("Handled API error: %s", message, exc_info=False)
        return error_response(status, message)

    log.exception("Unhandled server error")
    return error_response(500,"Internal server error")