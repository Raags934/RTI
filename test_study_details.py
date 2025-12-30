"""
Study Details Lambda Test Runner

Test study_details CRUD operations manually without Postman.

Usage: 
    python test_study_details.py <operation> [idea_id] [study_id] [data]

Examples:
    # CREATE STUDY DETAIL
    python test_study_details.py create '{"idea_id":1,"study_type":"Pilot","status":"Draft","research_question":"What is the efficacy?","potential_claims":"Claim text","primary_endpoints":"Primary endpoint","estimated_sample_size":100,"total_estimated_budget":50000.00,"budget_currency":"USD","pos":75.5,"created_by":2}'
    
    # GET STUDY DETAILS BY IDEA_ID
    python test_study_details.py get 1
    
    # UPDATE STUDY DETAIL
    python test_study_details.py update 1 '{"study_type":"Study","status":"Open","pos":80.0,"updated_by":2}'
    python test_study_details.py update 1 '{"research_question":"Updated question","updated_by":2}'
    
    # DELETE STUDY DETAIL (soft delete)
    python test_study_details.py delete 1
    python test_study_details.py delete 1 '{"deleted_by":2}'
"""

import sys
import os
import json
sys.path.insert(0, os.path.abspath('.'))

from src.lambdas.study_details.main import lambda_handler


def print_usage():
    """Print usage instructions"""
    print(__doc__)


def run_test(operation, idea_id=None, study_id=None, data=None):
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
            print('Usage: python test_study_details.py create \'{"idea_id":1,"study_type":"Pilot","created_by":2}\'')
            return
        event["httpMethod"] = "POST"
        event["body"] = data
        
    elif operation == "get":
        if not idea_id:
            print("❌ Error: idea_id required for get operation")
            print('Usage: python test_study_details.py get <idea_id>')
            return
        event["httpMethod"] = "GET"
        event["pathParameters"] = {"idea_id": idea_id}
        
    elif operation == "update":
        if not study_id or not data:
            print("❌ Error: study_id and JSON data required for update operation")
            print('Usage: python test_study_details.py update <study_id> \'{"status":"Open","updated_by":2}\'')
            return
        event["httpMethod"] = "PUT"
        event["pathParameters"] = {"id": study_id}
        event["body"] = data
        
    elif operation == "delete":
        if not study_id:
            print("❌ Error: study_id required for delete operation")
            print('Usage: python test_study_details.py delete <study_id>')
            return
        event["httpMethod"] = "DELETE"
        event["pathParameters"] = {"id": study_id}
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
    idea_id = None
    study_id = None
    data = None
    
    if operation == "create":
        # For CREATE: 2nd arg is the JSON data
        data = sys.argv[2] if len(sys.argv) > 2 else None
        
    elif operation == "get":
        # For GET: 2nd arg is the idea_id
        idea_id = sys.argv[2] if len(sys.argv) > 2 else None
        
    elif operation == "update":
        # For UPDATE: 2nd arg is study_id, 3rd arg is JSON data
        study_id = sys.argv[2] if len(sys.argv) > 2 else None
        data = sys.argv[3] if len(sys.argv) > 3 else None
        
    elif operation == "delete":
        # For DELETE: 2nd arg is study_id, 3rd arg is optional JSON data
        study_id = sys.argv[2] if len(sys.argv) > 2 else None
        data = sys.argv[3] if len(sys.argv) > 3 else None
    
    run_test(operation, idea_id, study_id, data)
