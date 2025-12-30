"""
Comments Lambda Test Runner

Test comments CRUD operations manually without Postman.

Usage: 
    python test_comments.py <operation> [entity_id] [comment_id] [data]

Examples:
    # CREATE COMMENT
    python test_comments.py create '{"entity_type":"ideas","entity_id":1,"comment_text":"Great idea!","commented_by":2}'
    python test_comments.py create '{"entity_type":"study_details","entity_id":1,"comment_text":"Looks good","commented_by":2,"parent_comment_id":1}'
    
    # GET COMMENTS BY ENTITY_ID
    python test_comments.py get 1
    
    # UPDATE COMMENT
    python test_comments.py update 1 '{"comment_text":"Updated comment text"}'
    python test_comments.py update 1 '{"is_active":false}'
    
    # DELETE COMMENT (soft delete)
    python test_comments.py delete 1
    python test_comments.py delete 1 '{"deleted_by":2}'
"""

import sys
import os
import json
sys.path.insert(0, os.path.abspath('.'))

from src.lambdas.comments.main import lambda_handler


def print_usage():
    """Print usage instructions"""
    print(__doc__)


def run_test(operation, entity_id=None, comment_id=None, data=None):
    """Execute the test"""
    
    # Build event based on operation
    event = {
        "pathParameters": None,
        "queryStringParameters": None,
        "body": None
    }
    
    if operation == "create":
        if not data:
            print("❌ Error: JSON data required for create operation")
            print('Usage: python test_comments.py create \'{"entity_type":"ideas","entity_id":1,"comment_text":"Test","commented_by":2}\'')
            return
        event["httpMethod"] = "POST"
        event["body"] = data
        
    elif operation == "get":
        if not entity_id:
            print("❌ Error: entity_id required for get operation")
            print('Usage: python test_comments.py get <entity_id>')
            return
        event["httpMethod"] = "GET"
        event["pathParameters"] = {"entity_id": entity_id}
        
    elif operation == "update":
        if not comment_id or not data:
            print("❌ Error: comment_id and JSON data required for update operation")
            print('Usage: python test_comments.py update <comment_id> \'{"comment_text":"Updated"}\'')
            return
        event["httpMethod"] = "PUT"
        event["pathParameters"] = {"id": comment_id}
        event["body"] = data
        
    elif operation == "delete":
        if not comment_id:
            print("❌ Error: comment_id required for delete operation")
            print('Usage: python test_comments.py delete <comment_id>')
            return
        event["httpMethod"] = "DELETE"
        event["pathParameters"] = {"id": comment_id}
        event["body"] = data  # Optional: pass deleted_by
    
    else:
        print(f"❌ Error: Unknown operation '{operation}'")
        print_usage()
        return
    
    # Execute lambda
    print("=" * 70)
    print(f"🧪 Testing: {operation.upper()}")
    print("=" * 70)
    print(f"📤 Event: {json.dumps(event, indent=2)}")
    print("-" * 70)
    
    try:
        response = lambda_handler(event, None)
        print(f"📥 Response:")
        print(json.dumps(response, indent=2))
        
        # Pretty print the body if it exists
        if "body" in response:
            body = json.loads(response["body"])
            print("\n" + "=" * 70)
            print("📋 Response Body:")
            print("=" * 70)
            print(json.dumps(body, indent=2))
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)
    
    operation = sys.argv[1]  # create, get, update, delete
    
    # Parse arguments based on operation type
    entity_id = None
    comment_id = None
    data = None
    
    if operation == "create":
        # For CREATE: 2nd arg is the JSON data
        data = sys.argv[2] if len(sys.argv) > 2 else None
        
    elif operation == "get":
        # For GET: 2nd arg is the entity_id
        entity_id = sys.argv[2] if len(sys.argv) > 2 else None
        
    elif operation == "update":
        # For UPDATE: 2nd arg is comment_id, 3rd arg is JSON data
        comment_id = sys.argv[2] if len(sys.argv) > 2 else None
        data = sys.argv[3] if len(sys.argv) > 3 else None
        
    elif operation == "delete":
        # For DELETE: 2nd arg is comment_id, 3rd arg is optional JSON data
        comment_id = sys.argv[2] if len(sys.argv) > 2 else None
        data = sys.argv[3] if len(sys.argv) > 3 else None
    
    run_test(operation, entity_id, comment_id, data)
