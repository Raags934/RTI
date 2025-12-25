"""
Universal Admin CRUD Test Runner

Test any CRUD operation on any admin table without creating separate scripts.

Usage: 
    python test_admin.py <table> <operation> [id] [data]

Examples:
    # GET ALL
    python test_admin.py brands get-all
    python test_admin.py franchises get-all
    
    # GET BY ID
    python test_admin.py brands get 1
    python test_admin.py products get 5
    
    # CREATE
    python test_admin.py brands create '{"brand_name":"Test","ta_id":1}'
    python test_admin.py franchises create '{"franchise_name":"Test","franchise_code":"TS"}'
    
    # UPDATE
    python test_admin.py brands update 1 '{"brand_name":"Updated Name"}'
    
    # DELETE
    python test_admin.py brands delete 1
"""

import sys
import os
import json
sys.path.insert(0, os.path.abspath('.'))

# Lambda imports
LAMBDA_MAP = {
    "franchises": "src.lambdas.admin.franchises.main",
    "products": "src.lambdas.admin.products.main",
    "brands": "src.lambdas.admin.brands.main",
    "therapeutic-areas": "src.lambdas.admin.therapeutic_areas.main",
    "functions": "src.lambdas.admin.functions.main",
}



def run_test(table, operation, resource_id=None, data=None):
    """Execute the test"""
    try:
        module_path = LAMBDA_MAP[table]
        module = __import__(module_path, fromlist=['lambda_handler'])
        lambda_handler = module.lambda_handler
    except ImportError as e:
        print(" Error importing lambda: {e}")
        return
    
    # Build event based on operation
    event = {
        "pathParameters": None,
        "queryStringParameters": None,
    }
    
    if operation == "get-all":
        event["httpMethod"] = "GET"
        
    elif operation == "get":
        if not resource_id:
            print(" Error: ID required for get operation")
            print("Usage: python test_admin.py <table> get <id>")
            return
        event["httpMethod"] = "GET"
        event["pathParameters"] = {"id": resource_id}
        
    elif operation == "create":
        if not data:
            print(" Error: JSON data required for create operation")
            print('Usage: python test_admin.py <table> create \'{"field":"value"}\'')
            return
        event["httpMethod"] = "POST"
        event["body"] = data


        
    elif operation == "update":
        if not resource_id or not data:
            print("Error: ID and JSON data required for update operation")
            print('Usage: python test_admin.py <table> update <id> \'{"field":"value"}\'')
            return
        event["httpMethod"] = "PUT"
        event["pathParameters"] = {"id": resource_id}
        event["body"] = data
        
    elif operation == "delete":
        if not resource_id:
            print("Error: ID required for delete operation")
            print("Usage: python test_admin.py <table> delete <id>")
            return
        event["httpMethod"] = "DELETE"
        event["pathParameters"] = {"id": resource_id}
    
    # Execute lambda
    print("-" * 60)
    print(lambda_handler(event, None))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print_usage()
        sys.exit(1)
    
    table = sys.argv[1] #brands,franchises,products,therapeutic-areas,functions
    operation = sys.argv[2] #get-all,get,create,update,delete
    
    # Parse arguments based on operation type
    resource_id = None
    data = None
    
    if operation in ["get", "delete"]:
        # For GET BY ID and DELETE: 3rd arg is the ID
        resource_id = sys.argv[3] if len(sys.argv) > 3 else None
        
    elif operation == "create":
        # For CREATE: 3rd arg is the JSON data (no ID needed)
        data = sys.argv[3] if len(sys.argv) > 3 else None
        
    elif operation == "update":
        # For UPDATE: 3rd arg is ID, 4th arg is JSON data
        resource_id = sys.argv[3] if len(sys.argv) > 3 else None
        data = sys.argv[4] if len(sys.argv) > 4 else None
    run_test(table, operation, resource_id, data)
