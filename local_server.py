"""
Local Flask Server for RTI Portal Service
Implements all API endpoints from YML configuration files for Postman testing
"""

from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath('.'))

app = Flask(__name__)
CORS(app)  # Enable CORS for Postman testing

# Lambda handler imports
from src.lambdas.franchises.main import lambda_handler as franchises_handler
from src.lambdas.products.main import lambda_handler as products_handler
from src.lambdas.brands.main import lambda_handler as brands_handler
from src.lambdas.therapeutic_areas.main import lambda_handler as therapeutic_areas_handler
from src.lambdas.functions.main import lambda_handler as functions_handler
from src.lambdas.user_roles.main import lambda_handler as user_roles_handler
from src.lambdas.research_pathways.main import lambda_handler as research_pathways_handler
from src.lambdas.function_membership.main import lambda_handler as function_membership_handler
from src.lambdas.user_therapeutic_areas.main import lambda_handler as user_therapeutic_areas_handler
from src.lambdas.add_idea.main import lambda_handler as add_idea_handler
from src.lambdas.get_all_ideas.main import lambda_handler as get_all_ideas_handler
from src.lambdas.get_idea_by_id.main import lambda_handler as get_idea_by_id_handler
from src.lambdas.update_idea.main import lambda_handler as update_idea_handler
from src.lambdas.delete_idea.main import lambda_handler as delete_idea_handler
from src.lambdas.comments.main import lambda_handler as comments_handler
from src.lambdas.study_details.main import lambda_handler as study_details_handler
from src.lambdas.export_idea.main import lambda_handler as export_idea_handler
# from src.lambdas.send_email.main import lambda_handler as send_email_handler
from src.lambdas.dropdown_values.main import lambda_handler as dropdown_values_handler
from src.lambdas.idea_workflow.main import lambda_handler as idea_workflow_handler
from src.lambdas.get_all_user_detail.main import lambda_handler as get_all_user_detail_handler
from src.lambdas.audit_log_details.main import lambda_handler as audit_log_details_handler



def create_lambda_event(method, path_params=None, query_params=None, body=None):
    """Convert Flask request to Lambda event format"""
    event = {
        "httpMethod": method,
        "pathParameters": path_params,
        "queryStringParameters": query_params,
        "body": body
    }
    return event


def handle_lambda_response(lambda_response):
    """Convert Lambda response to Flask response"""
    status_code = lambda_response.get('statusCode', 200)
    body = lambda_response.get('body', '{}')
    
    # Parse body if it's a string
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except:
            pass
    
    response = make_response(jsonify(body), status_code)
    
    # Add CORS headers
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    
    return response


# ============================================
# FRANCHISES ENDPOINTS
# ============================================
@app.route('/franchises', methods=['GET', 'POST'])
def franchises():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = franchises_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = franchises_handler(event, None)
        return handle_lambda_response(response)


@app.route('/franchises/<int:id>', methods=['PUT', 'DELETE'])
def franchises_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = franchises_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = franchises_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# PRODUCTS ENDPOINTS
# ============================================
@app.route('/products', methods=['GET', 'POST'])
def products():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = products_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = products_handler(event, None)
        return handle_lambda_response(response)


@app.route('/products/<int:id>', methods=['PUT', 'DELETE'])
def products_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = products_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = products_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# BRANDS ENDPOINTS
# ============================================
@app.route('/brands', methods=['GET', 'POST'])
def brands():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = brands_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = brands_handler(event, None)
        return handle_lambda_response(response)


@app.route('/brands/<int:id>', methods=['PUT', 'DELETE'])
def brands_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = brands_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = brands_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# THERAPEUTIC AREAS ENDPOINTS
# ============================================
@app.route('/therapeutic_areas', methods=['GET', 'POST'])
def therapeutic_areas():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = therapeutic_areas_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = therapeutic_areas_handler(event, None)
        return handle_lambda_response(response)


@app.route('/therapeutic_areas/<int:id>', methods=['PUT', 'DELETE'])
def therapeutic_areas_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = therapeutic_areas_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = therapeutic_areas_handler(event, None)
        return handle_lambda_response(response)


@app.route('/therapeutic_areas/users', methods=['POST'])
def therapeutic_areas_users():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = user_therapeutic_areas_handler(event, None)
    return handle_lambda_response(response)


@app.route('/therapeutic_areas/users/<int:user_id>/<int:ta_id>', methods=['DELETE'])
def therapeutic_areas_users_delete(user_id, ta_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'user_id': str(user_id), 'ta_id': str(ta_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = user_therapeutic_areas_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# FUNCTIONS ENDPOINTS
# ============================================
@app.route('/functions', methods=['GET', 'POST'])
def functions():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = functions_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = functions_handler(event, None)
        return handle_lambda_response(response)


@app.route('/functions/<int:id>', methods=['PUT', 'DELETE'])
def functions_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = functions_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = functions_handler(event, None)
        return handle_lambda_response(response)


@app.route('/functions/members', methods=['POST'])
def functions_members():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = function_membership_handler(event, None)
    return handle_lambda_response(response)


@app.route('/functions/members/<int:function_id>/<int:user_id>', methods=['DELETE'])
def functions_members_delete(function_id, user_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'function_id': str(function_id), 'user_id': str(user_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = function_membership_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# USER ROLES ENDPOINTS
# ============================================
@app.route('/user_roles', methods=['POST'])
def user_roles():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = user_roles_handler(event, None)
    return handle_lambda_response(response)


@app.route('/user_roles/<int:user_id>/<int:role_id>', methods=['DELETE'])
def user_roles_delete(user_id, role_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'user_id': str(user_id), 'role_id': str(role_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = user_roles_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# RESEARCH PATHWAYS ENDPOINTS
# ============================================
@app.route('/research_pathways', methods=['GET', 'POST'])
def research_pathways():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = research_pathways_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = research_pathways_handler(event, None)
        return handle_lambda_response(response)


@app.route('/research_pathways/<int:id>', methods=['PUT', 'DELETE'])
def research_pathways_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = research_pathways_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = research_pathways_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# USER DETAILS ENDPOINT
# ============================================
@app.route('/user_details', methods=['GET'])
def user_details():
    query_params = dict(request.args)
    event = create_lambda_event('GET', query_params=query_params if query_params else None)
    response = get_all_user_detail_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# AUDIT LOGS ENDPOINT
# ============================================
@app.route('/audit_logs/<int:id>', methods=['GET'])
def audit_logs(id):
    event = create_lambda_event('GET', path_params={'id': str(id)})
    response = audit_log_details_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# IDEAS ENDPOINTS
# ============================================
@app.route('/ideas', methods=['GET', 'POST'])
def ideas_create():
    if request.method == 'GET':
        # GET all ideas with optional query parameters
        query_params = dict(request.args)
        event = create_lambda_event('GET', query_params=query_params if query_params else None)
        response = get_all_ideas_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_idea_handler(event, None)
        return handle_lambda_response(response)


@app.route('/ideas/<path:email_or_id>', methods=['GET', 'PUT', 'DELETE'])
def ideas_by_email_or_id(email_or_id):
    # Check if it's an email (contains @) or an ID
    if '@' in email_or_id:
        # GET all ideas by email (legacy support)
        query_params = dict(request.args)
        query_params['email'] = email_or_id
        event = create_lambda_event('GET', query_params=query_params)
        response = get_all_ideas_handler(event, None)
        return handle_lambda_response(response)
    else:
        # GET, PUT, or DELETE by idea_id
        if request.method == 'GET':
            event = create_lambda_event('GET', path_params={'idea_id': email_or_id})
            response = get_idea_by_id_handler(event, None)
            return handle_lambda_response(response)
        
        elif request.method == 'PUT':
            event = create_lambda_event('PUT', path_params={'idea_id': email_or_id}, body=request.get_data(as_text=True))
            response = update_idea_handler(event, None)
            return handle_lambda_response(response)
        
        elif request.method == 'DELETE':
            event = create_lambda_event('DELETE', path_params={'idea_id': email_or_id})
            response = delete_idea_handler(event, None)
            return handle_lambda_response(response)


# ============================================
# IDEA WORKFLOW ENDPOINTS
# ============================================
@app.route('/ideas/draft', methods=['POST'])
def ideas_draft():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    event['path'] = '/ideas/draft'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/reviewed', methods=['PUT'])
def ideas_reviewed(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/reviewed'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/assessed', methods=['PUT'])
def ideas_assessed(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/assessed'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/harmonization', methods=['PUT'])
def ideas_harmonization(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/harmonization'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/product-prioritization', methods=['PUT'])
def ideas_product_prioritization(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/product-prioritization'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/ta-prioritization', methods=['PUT'])
def ideas_ta_prioritization(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/ta-prioritization'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/funding', methods=['PUT'])
def ideas_funding(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/funding'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/non-funding', methods=['PUT'])
def ideas_non_funding(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/non-funding'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/data-checker', methods=['PUT'])
def ideas_data_checker(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/data-checker'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/need-info', methods=['PUT'])
def ideas_need_info(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/need-info'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/abandon', methods=['PUT'])
def ideas_abandon(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/abandon'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/reset', methods=['PUT'])
def ideas_reset(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/reset'
    response = idea_workflow_handler(event, None)
    return handle_lambda_response(response) 


# ============================================
# COMMENTS ENDPOINTS
# ============================================
@app.route('/comments', methods=['POST'])
def comments_create():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = comments_handler(event, None)
    return handle_lambda_response(response)


@app.route('/comments/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def comments_by_id(id):
    if request.method == 'GET':
        # GET comments by entity_id
        event = create_lambda_event('GET', path_params={'id': str(id)})
        response = comments_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = comments_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = comments_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# STUDY DETAILS ENDPOINTS
# ============================================
@app.route('/study_details', methods=['POST'])
def study_details_create():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = study_details_handler(event, None)
    return handle_lambda_response(response)


@app.route('/study_details/draft', methods=['POST'])
def study_details_draft():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    event['path'] = '/study_details/draft'
    response = study_details_handler(event, None)
    return handle_lambda_response(response)


@app.route('/study_details/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def study_details_by_id(id):
    if request.method == 'GET':
        # GET study details by idea_id
        event = create_lambda_event('GET', path_params={'id': str(id)})
        response = study_details_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = study_details_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = study_details_handler(event, None)
        return handle_lambda_response(response)


@app.route('/study_details/<int:id>/need-info', methods=['PUT'])
def study_details_need_info(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/study_details/{id}/need-info'
    response = study_details_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# EXPORT & EMAIL ENDPOINTS
# ============================================
@app.route('/export_idea', methods=['POST'])
def export_idea():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = export_idea_handler(event, None)
    return handle_lambda_response(response)


@app.route('/send_email', methods=['POST'])
def send_email():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = send_email_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# DROPDOWN VALUES ENDPOINT
# ============================================
@app.route('/dropdown_values', methods=['GET'])
def dropdown_values():
    event = create_lambda_event('GET')
    response = dropdown_values_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# HEALTH CHECK
# ============================================
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'RTI Portal Local Server is running',
        'endpoints': {
            'admin_crud': [
                '/franchises',
                '/products',
                '/brands',
                '/therapeutic_areas',
                '/functions',
                '/user_roles',
                '/research_pathways'
            ],
            'ideas_management': [
                '/ideas',
                '/ideas/draft',
                '/ideas/<id>/reviewed',
                '/ideas/<id>/assessed',
                '/ideas/<id>/harmonization',
                '/ideas/<id>/product-prioritization',
                '/ideas/<id>/ta-prioritization',
                '/ideas/<id>/funding',
                '/comments',
                '/study_details',
                '/export_idea',
                '/send_email'
            ],
            'utilities': [
                '/dropdown_values',
                '/health'
            ]
        }
    })


if __name__ == '__main__':
    print("=" * 60)
    print("RTI Portal Local Server")
    print("=" * 60)
    print("Server starting on http://localhost:5000")
    print("\nAvailable endpoints:")
    print("\nAdmin CRUD Operations:")
    print("  - /franchises (GET, POST)")
    print("  - /franchises/<id> (PUT, DELETE)")
    print("  - /products (GET, POST)")
    print("  - /products/<id> (PUT, DELETE)")
    print("  - /brands (GET, POST)")
    print("  - /brands/<id> (PUT, DELETE)")
    print("  - /therapeutic_areas (GET, POST)")
    print("  - /therapeutic_areas/<id> (PUT, DELETE)")
    print("  - /therapeutic_areas/users (POST)")
    print("  - /therapeutic_areas/users/<user_id>/<ta_id> (DELETE)")
    print("  - /functions (GET, POST)")
    print("  - /functions/<id> (PUT, DELETE)")
    print("  - /functions/members (POST)")
    print("  - /functions/members/<function_id>/<user_id> (DELETE)")
    print("  - /user_roles (POST)")
    print("  - /user_roles/<user_id>/<role_id> (DELETE)")
    print("  - /research_pathways (GET, POST)")
    print("  - /research_pathways/<id> (PUT, DELETE)")
    print("\nIdeas Management:")
    print("  - /ideas (POST)")
    print("  - /ideas/<email> (GET with query params)")
    print("  - /ideas/<idea_id> (GET, PUT, DELETE)")
    print("\nIdea Workflow:")
    print("  - /ideas/draft (POST)")
    print("  - /ideas/<id>/reviewed (PUT)")
    print("  - /ideas/<id>/assessed (PUT)")
    print("  - /ideas/<id>/harmonization (PUT)")
    print("  - /ideas/<id>/product-prioritization (PUT)")
    print("  - /ideas/<id>/ta-prioritization (PUT)")
    print("  - /ideas/<id>/funding (PUT)")
    print("\nComments & Study Details:")
    print("  - /comments (POST)")
    print("  - /comments/<entity_id> (GET)")
    print("  - /comments/<id> (PUT, DELETE)")
    print("  - /study_details (POST)")
    print("  - /study_details/<idea_id> (GET)")
    print("  - /study_details/<id> (PUT, DELETE)")
    print("  - /export_idea (POST)")
    print("  - /send_email (POST)")
    print("\nUtilities:")
    print("  - /dropdown_values (GET)")
    print("  - /health (GET)")
    print("\n" + "=" * 60)
    print("Ready for Postman testing!")
    print("=" * 60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
