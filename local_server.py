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
from src.lambdas.add_franchise.main import lambda_handler as add_franchise_handler
from src.lambdas.get_all_franchises.main import lambda_handler as get_all_franchises_handler
from src.lambdas.update_franchise.main import lambda_handler as update_franchise_handler
from src.lambdas.delete_franchise.main import lambda_handler as delete_franchise_handler
from src.lambdas.add_product.main import lambda_handler as add_product_handler
from src.lambdas.get_all_products.main import lambda_handler as get_all_products_handler
from src.lambdas.update_product.main import lambda_handler as update_product_handler
from src.lambdas.delete_product.main import lambda_handler as delete_product_handler
from src.lambdas.add_brand.main import lambda_handler as add_brand_handler
from src.lambdas.get_all_brands.main import lambda_handler as get_all_brands_handler
from src.lambdas.update_brand.main import lambda_handler as update_brand_handler
from src.lambdas.delete_brand.main import lambda_handler as delete_brand_handler
from src.lambdas.add_function.main import lambda_handler as add_function_handler
from src.lambdas.get_all_functions.main import lambda_handler as get_all_functions_handler
from src.lambdas.update_function.main import lambda_handler as update_function_handler
from src.lambdas.delete_function.main import lambda_handler as delete_function_handler
from src.lambdas.add_function_membership.main import lambda_handler as add_function_membership_handler
from src.lambdas.delete_function_membership.main import lambda_handler as delete_function_membership_handler
from src.lambdas.add_therapeutic_area.main import lambda_handler as add_therapeutic_area_handler
from src.lambdas.get_all_therapeutic_areas.main import lambda_handler as get_all_therapeutic_areas_handler
from src.lambdas.update_therapeutic_area.main import lambda_handler as update_therapeutic_area_handler
from src.lambdas.delete_therapeutic_area.main import lambda_handler as delete_therapeutic_area_handler
from src.lambdas.add_user_therapeutic_area.main import lambda_handler as add_user_therapeutic_area_handler
from src.lambdas.delete_user_therapeutic_area.main import lambda_handler as delete_user_therapeutic_area_handler
from src.lambdas.add_user_role.main import lambda_handler as add_user_role_handler
from src.lambdas.delete_user_role.main import lambda_handler as delete_user_role_handler
from src.lambdas.add_research_pathway.main import lambda_handler as add_research_pathway_handler
from src.lambdas.get_all_research_pathways.main import lambda_handler as get_all_research_pathways_handler
from src.lambdas.update_research_pathway.main import lambda_handler as update_research_pathway_handler
from src.lambdas.delete_research_pathway.main import lambda_handler as delete_research_pathway_handler
from src.lambdas.add_dropdown_value.main import lambda_handler as add_dropdown_value_handler
from src.lambdas.get_all_dropdown_values.main import lambda_handler as get_all_dropdown_values_handler
from src.lambdas.update_dropdown_value.main import lambda_handler as update_dropdown_value_handler
from src.lambdas.delete_dropdown_value.main import lambda_handler as delete_dropdown_value_handler
from src.lambdas.add_idea.main import lambda_handler as add_idea_handler
from src.lambdas.get_all_ideas.main import lambda_handler as get_all_ideas_handler
from src.lambdas.get_idea_by_id.main import lambda_handler as get_idea_by_id_handler
from src.lambdas.update_idea.main import lambda_handler as update_idea_handler
from src.lambdas.delete_idea.main import lambda_handler as delete_idea_handler
from src.lambdas.add_comment.main import lambda_handler as add_comment_handler
from src.lambdas.get_comments_by_entity.main import lambda_handler as get_comments_by_entity_handler
from src.lambdas.update_comment.main import lambda_handler as update_comment_handler
from src.lambdas.delete_comment.main import lambda_handler as delete_comment_handler
from src.lambdas.add_study_detail.main import lambda_handler as add_study_detail_handler
from src.lambdas.get_study_details_by_idea.main import lambda_handler as get_study_details_by_idea_handler
from src.lambdas.update_study_detail.main import lambda_handler as update_study_detail_handler
from src.lambdas.delete_study_detail.main import lambda_handler as delete_study_detail_handler
from src.lambdas.create_draft_study_detail.main import lambda_handler as create_draft_study_detail_handler
from src.lambdas.update_study_detail_need_info.main import lambda_handler as update_study_detail_need_info_handler
from src.lambdas.export_idea.main import lambda_handler as export_idea_handler
# from src.lambdas.send_email.main import lambda_handler as send_email_handler
from src.lambdas.create_draft_idea.main import lambda_handler as create_draft_idea_handler
from src.lambdas.update_idea_reviewed.main import lambda_handler as update_idea_reviewed_handler
from src.lambdas.update_idea_assessed.main import lambda_handler as update_idea_assessed_handler
from src.lambdas.update_idea_harmonization.main import lambda_handler as update_idea_harmonization_handler
from src.lambdas.update_idea_data_checker.main import lambda_handler as update_idea_data_checker_handler
from src.lambdas.update_idea_product_prioritization.main import lambda_handler as update_idea_product_prioritization_handler
from src.lambdas.update_idea_ta_prioritization.main import lambda_handler as update_idea_ta_prioritization_handler
from src.lambdas.update_idea_funding.main import lambda_handler as update_idea_funding_handler
from src.lambdas.update_idea_non_funding.main import lambda_handler as update_idea_non_funding_handler
from src.lambdas.update_idea_need_info.main import lambda_handler as update_idea_need_info_handler
from src.lambdas.update_idea_abandon.main import lambda_handler as update_idea_abandon_handler
from src.lambdas.update_idea_reset.main import lambda_handler as update_idea_reset_handler
from src.lambdas.user_details.main import lambda_handler as user_details_handler
from src.lambdas.audit_logs.main import lambda_handler as audit_logs_handler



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
        response = get_all_franchises_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_franchise_handler(event, None)
        return handle_lambda_response(response)


@app.route('/franchises/<int:id>', methods=['PUT', 'DELETE'])
def franchises_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_franchise_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_franchise_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# PRODUCTS ENDPOINTS
# ============================================
@app.route('/products', methods=['GET', 'POST'])
def products():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_products_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_product_handler(event, None)
        return handle_lambda_response(response)


@app.route('/products/<int:id>', methods=['PUT', 'DELETE'])
def products_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_product_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_product_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# BRANDS ENDPOINTS
# ============================================
@app.route('/brands', methods=['GET', 'POST'])
def brands():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_brands_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_brand_handler(event, None)
        return handle_lambda_response(response)


@app.route('/brands/<int:id>', methods=['PUT', 'DELETE'])
def brands_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_brand_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_brand_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# THERAPEUTIC AREAS ENDPOINTS
# ============================================
@app.route('/therapeutic_areas', methods=['GET', 'POST'])
def therapeutic_areas():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_therapeutic_areas_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_therapeutic_area_handler(event, None)
        return handle_lambda_response(response)


@app.route('/therapeutic_areas/<int:id>', methods=['PUT', 'DELETE'])
def therapeutic_areas_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_therapeutic_area_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_therapeutic_area_handler(event, None)
        return handle_lambda_response(response)


@app.route('/therapeutic_areas/users', methods=['POST'])
def therapeutic_areas_users():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = add_user_therapeutic_area_handler(event, None)
    return handle_lambda_response(response)


@app.route('/therapeutic_areas/users/<int:user_id>/<int:ta_id>', methods=['DELETE'])
def therapeutic_areas_users_delete(user_id, ta_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'user_id': str(user_id), 'ta_id': str(ta_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = delete_user_therapeutic_area_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# FUNCTIONS ENDPOINTS
# ============================================
@app.route('/functions', methods=['GET', 'POST'])
def functions():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_functions_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_function_handler(event, None)
        return handle_lambda_response(response)


@app.route('/functions/<int:id>', methods=['PUT', 'DELETE'])
def functions_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_function_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_function_handler(event, None)
        return handle_lambda_response(response)


@app.route('/functions/members', methods=['POST'])
def functions_members():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = add_function_membership_handler(event, None)
    return handle_lambda_response(response)


@app.route('/functions/members/<int:function_id>/<int:user_id>', methods=['DELETE'])
def functions_members_delete(function_id, user_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'function_id': str(function_id), 'user_id': str(user_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = delete_function_membership_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# USER ROLES ENDPOINTS
# ============================================
@app.route('/user_roles', methods=['POST'])
def user_roles():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = add_user_role_handler(event, None)
    return handle_lambda_response(response)


@app.route('/user_roles/<int:user_id>/<int:role_id>', methods=['DELETE'])
def user_roles_delete(user_id, role_id):
    deassigned_by = request.args.get('deassigned_by')
    event = create_lambda_event(
        'DELETE',
        path_params={'user_id': str(user_id), 'role_id': str(role_id)},
        query_params={'deassigned_by': deassigned_by} if deassigned_by else None
    )
    response = delete_user_role_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# RESEARCH PATHWAYS ENDPOINTS
# ============================================
@app.route('/research_pathways', methods=['GET', 'POST'])
def research_pathways():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_research_pathways_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_research_pathway_handler(event, None)
        return handle_lambda_response(response)


@app.route('/research_pathways/<int:id>', methods=['PUT', 'DELETE'])
def research_pathways_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_research_pathway_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_research_pathway_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# USER DETAILS ENDPOINT
# ============================================
@app.route('/user_details', methods=['GET'])
def user_details():
    query_params = dict(request.args)
    event = create_lambda_event('GET', query_params=query_params if query_params else None)
    response = user_details_handler(event, None)
    return handle_lambda_response(response)


# ============================================
# AUDIT LOGS ENDPOINT
# ============================================
@app.route('/audit_logs/<int:id>', methods=['GET'])
def audit_logs(id):
    event = create_lambda_event('GET', path_params={'id': str(id)})
    response = audit_logs_handler(event, None)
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
    response = create_draft_idea_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/reviewed', methods=['PUT'])
def ideas_reviewed(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/reviewed'
    response = update_idea_reviewed_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/assessed', methods=['PUT'])
def ideas_assessed(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/assessed'
    response = update_idea_assessed_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/harmonization', methods=['PUT'])
def ideas_harmonization(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/harmonization'
    response = update_idea_harmonization_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/product-prioritization', methods=['PUT'])
def ideas_product_prioritization():
    event = create_lambda_event('PUT', body=request.get_data(as_text=True))
    event['path'] = '/ideas/product-prioritization'
    response = update_idea_product_prioritization_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/ta-prioritization', methods=['PUT'])
def ideas_ta_prioritization():
    event = create_lambda_event('PUT', body=request.get_data(as_text=True))
    event['path'] = '/ideas/ta-prioritization'
    response = update_idea_ta_prioritization_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/funding', methods=['PUT'])
def ideas_funding(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/funding'
    response = update_idea_funding_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/non-funding', methods=['PUT'])
def ideas_non_funding(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/non-funding'
    response = update_idea_non_funding_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/data-checker', methods=['PUT'])
def ideas_data_checker(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/data-checker'
    response = update_idea_data_checker_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/need-info', methods=['PUT'])
def ideas_need_info(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/need-info'
    response = update_idea_need_info_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/abandon', methods=['PUT'])
def ideas_abandon(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/abandon'
    response = update_idea_abandon_handler(event, None)
    return handle_lambda_response(response)


@app.route('/ideas/<int:id>/reset', methods=['PUT'])
def ideas_reset(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/ideas/{id}/reset'
    response = update_idea_reset_handler(event, None)
    return handle_lambda_response(response) 


# ============================================
# COMMENTS ENDPOINTS
# ============================================
@app.route('/comments', methods=['POST'])
def comments_create():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = add_comment_handler(event, None)
    return handle_lambda_response(response)


@app.route('/comments/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def comments_by_id(id):
    if request.method == 'GET':
        # GET comments by entity_id
        event = create_lambda_event('GET', path_params={'id': str(id)})
        response = get_comments_by_entity_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_comment_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_comment_handler(event, None)
        return handle_lambda_response(response)


# ============================================
# STUDY DETAILS ENDPOINTS
# ============================================
@app.route('/study_details', methods=['POST'])
def study_details_create():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    response = add_study_detail_handler(event, None)
    return handle_lambda_response(response)


@app.route('/study_details/draft', methods=['POST'])
def study_details_draft():
    event = create_lambda_event('POST', body=request.get_data(as_text=True))
    event['path'] = '/study_details/draft'
    response = create_draft_study_detail_handler(event, None)
    return handle_lambda_response(response)


@app.route('/study_details/<int:id>', methods=['GET', 'PUT', 'DELETE'])
def study_details_by_id(id):
    if request.method == 'GET':
        # GET study details by idea_id
        event = create_lambda_event('GET', path_params={'id': str(id)})
        response = get_study_details_by_idea_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_study_detail_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_study_detail_handler(event, None)
        return handle_lambda_response(response)


@app.route('/study_details/<int:id>/need-info', methods=['PUT'])
def study_details_need_info(id):
    event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
    event['path'] = f'/study_details/{id}/need-info'
    response = update_study_detail_need_info_handler(event, None)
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
@app.route('/dropdown_values', methods=['GET', 'POST'])
def dropdown_values():
    if request.method == 'GET':
        event = create_lambda_event('GET')
        response = get_all_dropdown_values_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'POST':
        event = create_lambda_event('POST', body=request.get_data(as_text=True))
        response = add_dropdown_value_handler(event, None)
        return handle_lambda_response(response)


@app.route('/dropdown_values/<int:id>', methods=['PUT', 'DELETE'])
def dropdown_values_by_id(id):
    if request.method == 'PUT':
        event = create_lambda_event('PUT', path_params={'id': str(id)}, body=request.get_data(as_text=True))
        response = update_dropdown_value_handler(event, None)
        return handle_lambda_response(response)
    
    elif request.method == 'DELETE':
        event = create_lambda_event('DELETE', path_params={'id': str(id)})
        response = delete_dropdown_value_handler(event, None)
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
                '/ideas/product-prioritization',
                '/ideas/ta-prioritization',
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
    print("  - /ideas/product-prioritization (PUT) - Bulk operation")
    print("  - /ideas/ta-prioritization (PUT) - Bulk operation")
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
