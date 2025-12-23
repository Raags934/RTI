import json
DEFAULT_HEADERS = {"Content-Type": "application/json"}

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