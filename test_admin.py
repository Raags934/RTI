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
    "franchises": "src.lambdas.franchises.main",
    "products": "src.lambdas.products.main",
    "brands": "src.lambdas.brands.main",
    "therapeutic-areas": "src.lambdas.therapeutic_areas.main",
    "functions": "src.lambdas.functions.main",
    "research_pathways": "src.lambdas.research_pathways.main",
    "dropdown_values": "src.lambdas.dropdown_values.main",
    
    # Membership Lambdas
    "user-therapeutic-areas": "src.lambdas.user_therapeutic_areas.main",
    "function-membership": "src.lambdas.function_membership.main",
    "user-roles": "src.lambdas.user_roles.main",
}



def run_test(table, operation, resource_id=None, data=None, deassigned_by=None):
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
            return
        
        # Check if this is a membership Lambda (requires 3 params: id1, id2, deassigned_by)
        if table in ["user-therapeutic-areas", "function-membership", "user-roles"]:
            # Membership delete requires: resource_id (id1), data (id2), and extra param (deassigned_by)
            if not data:
                print("Error: Membership delete requires 3 parameters")
                if table == "user-therapeutic-areas":
                    print("Usage: python test_admin.py user-therapeutic-areas delete <user_id> <ta_id> <deassigned_by>")
                elif table == "function-membership":
                    print("Usage: python test_admin.py function-membership delete <function_id> <user_id> <deassigned_by>")
                elif table == "user-roles":
                    print("Usage: python test_admin.py user-roles delete <user_id> <role_id> <deassigned_by>")
                return
            
            event["httpMethod"] = "DELETE"
            # For membership Lambdas, we need to set path parameters and query parameters
            # resource_id = first ID, data = second ID, and we'll get deassigned_by from argv
            
            if table == "user-therapeutic-areas":
                event["pathParameters"] = {"user_id": resource_id, "ta_id": data}
            elif table == "function-membership":
                event["pathParameters"] = {"function_id": resource_id, "user_id": data}
            elif table == "user-roles":
                event["pathParameters"] = {"user_id": resource_id, "role_id": data}
            
            # Set query parameter for deassigned_by
            if deassigned_by:
                event["queryStringParameters"] = {"deassigned_by": deassigned_by}
            else:
                print("Error: deassigned_by parameter is required")
                return
        else:
            # Regular entity delete (only needs 1 ID)
            event["httpMethod"] = "DELETE"
            event["pathParameters"] = {"id": resource_id}
            event["body"] = data  # Pass the body for soft delete flag
    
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
    
    if operation in ["get", "delete", "update"]: # 'get' added here to handle get by ID
        # For GET BY ID, DELETE and UPDATE: 3rd arg is the ID
        resource_id = sys.argv[3] if len(sys.argv) > 3 else None
    
    if operation == "update":
        # For UPDATE: 4th arg is JSON data
        data = sys.argv[4] if len(sys.argv) > 4 else None
    
    elif operation == "delete":
        # Check if this is a membership Lambda
        if table in ["user-therapeutic-areas", "function-membership", "user-roles"]:
            # For membership delete: 4th arg is second ID, 5th arg is deassigned_by
            data = sys.argv[4] if len(sys.argv) > 4 else None
            deassigned_by = sys.argv[5] if len(sys.argv) > 5 else None
            
            # Set query parameter for deassigned_by
            if deassigned_by:
                # We need to add this to the event after run_test is called
                # So we'll pass it as part of the data and handle it in run_test
                # Actually, let's create a modified run_test call
                pass
        else:
            # For regular entity DELETE: 4th arg is JSON data (for flag_soft_lock or is_active)
            data = sys.argv[4] if len(sys.argv) > 4 else None
        
    elif operation == "create":
        # For CREATE: 3rd arg is the JSON data (no ID needed)
        data = sys.argv[3] if len(sys.argv) > 3 else None
    
    # Special handling for membership delete - set query parameter
    if operation == "delete" and table in ["user-therapeutic-areas", "function-membership", "user-roles"]:
        deassigned_by = sys.argv[5] if len(sys.argv) > 5 else None
        # We'll modify run_test to accept this parameter
        run_test(table, operation, resource_id, data, deassigned_by)
    else:
        run_test(table, operation, resource_id, data)
