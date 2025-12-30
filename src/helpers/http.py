import json
import base64

DEFAULT_CORS_ORIGIN = "http://localhost:4200"
DEFAULT_CORS_HEADERS = "Content-Type,X-Api-Key"


def ok_response(idea_id=None, data=None, message=None, status_code=None, method=None):
    """
    Build a standardized HTTP response for JSON data.
    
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


def binary_response(
    file_bytes,
    content_type,
    filename=None,
    status_code=200,
    method=None,
    additional_headers=None
):
    """
    Build a standardized HTTP response for binary file data (e.g., Excel, PDF, images).
    
    Args:
        file_bytes: Binary file data (bytes)
        content_type: MIME type (e.g., 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        filename: Optional filename for Content-Disposition header
        status_code: HTTP status code (default: 200)
        method: HTTP method for CORS headers
        additional_headers: Optional dict of additional headers to include
    
    Returns:
        Lambda response dict with base64-encoded body
    """
    # Encode file to base64
    file_base64 = base64.b64encode(file_bytes).decode('utf-8')
    
    # Build headers
    headers = {
        "Content-Type": content_type,
        "Access-Control-Allow-Origin": DEFAULT_CORS_ORIGIN,
        "Access-Control-Allow-Headers": DEFAULT_CORS_HEADERS,
    }
    
    # Add Content-Disposition header if filename provided
    if filename:
        headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    
    # Set CORS methods
    if method:
        headers["Access-Control-Allow-Methods"] = f"{method},OPTIONS"
    else:
        headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
    
    # Add any additional headers
    if additional_headers:
        headers.update(additional_headers)
    
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": file_base64,
        "isBase64Encoded": True
    }
