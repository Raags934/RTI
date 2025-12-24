import json
DEFAULT_HEADERS = {
    "Access-Control-Allow-Origin": "http://localhost:4200",
    "Access-Control-Allow-Headers": "Content-Type,X-Api-Key",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
}

def ok_response(idea_id=None,data=None, message="Success", status_code=None):
    body = {
        "status": status_code,
    }
   
    if data is not None:
        body["data"] = data
   
    if idea_id is not None:
        body["idea_id"] = idea_id

    if message is not None:
        body["message"] = message
   
    return {
        "statusCode":status_code,
        "headers":DEFAULT_HEADERS,
        "body":json.dumps(body,default=str)
    }
