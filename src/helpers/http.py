import json

DEFAULT_CORS_ORIGIN = "http://localhost:4200"
DEFAULT_CORS_HEADERS = "Content-Type,X-Api-Key"


def ok_response(idea_id=None, data=None, message="Success", status_code=None, method=None):
    """
    Build a standardized HTTP response.
    
    Args:
        idea_id: Optional idea ID (for backward compatibility)
        data: Response data payload
        message: Success message
        status_code: HTTP status code
        method: HTTP method (GET, POST, PUT, DELETE) - if provided, sets dynamic CORS headers
    """
    body = {
        "status": status_code,
    }
   
    if data is not None:
        body["data"] = data
   
    if idea_id is not None:
        body["idea_id"] = idea_id

    if message is not None:
        body["message"] = message
    
    # Build dynamic headers
    headers = {
        "Access-Control-Allow-Origin": DEFAULT_CORS_ORIGIN,
        "Access-Control-Allow-Headers": DEFAULT_CORS_HEADERS,
    }
    
    # Set dynamic Access-Control-Allow-Methods based on actual method
    if method:
        headers["Access-Control-Allow-Methods"] = f"{method},OPTIONS"
    else:
        # Fallback to all methods if not specified
        headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
   
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, default=str)
    }
