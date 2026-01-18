import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_NO_UPDATE_FIELDS,
    ERR_PRODUCT_ID_REQUIRED,
    ERR_PRODUCT_NOT_FOUND,
    HTTP_200_OK,
    METHOD_PUT,
    MSG_PRODUCT_UPDATED
)
from src.helpers.errors import bad_request_error, handle_error, not_found_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles PUT /products/{id} - Update product
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        # Get product_id from path parameters
        path_params = event.get("pathParameters") or {}
        product_id = path_params.get("id")
        
        if not product_id:
            raise bad_request_error(ERR_PRODUCT_ID_REQUIRED)
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        if not data:
            raise bad_request_error(ERR_NO_UPDATE_FIELDS)
        
        # Build UPDATE query
        set_parts = [f"{col} = %s" for col in data.keys()]
        set_sql = ", ".join(set_parts)
        params = list(data.values()) + [product_id]
        
        update_query = f"""
            UPDATE products
            SET {set_sql}
            WHERE product_id = %s
            RETURNING product_id;
        """
        
        result = execute_query(update_query, params)
        
        if not result:
            raise not_found_error(ERR_PRODUCT_NOT_FOUND)
        
        # Fetch the complete product data with brand object
        select_query = """
            SELECT 
                p.product_id,
                p.product_name,
                p.product_type,
                p.flag_soft_lock,
                
                -- Nested brand object
                json_build_object(
                    'brand_id', b.brand_id,
                    'brand_name', b.brand_name,
                    'ta_id', b.ta_id,
                    'flag_soft_lock', b.flag_soft_lock
                ) AS brand
                
            FROM products p
            LEFT JOIN brands b ON b.brand_id = p.brand_id
            WHERE p.product_id = %s;
        """
        
        rows = execute_query(select_query, [product_id])
        
        if not rows:
            raise not_found_error(ERR_PRODUCT_NOT_FOUND)
        
        # Log audit entry with only updated fields
        log_audit(
            entity_type="products",
            entity_id=product_id,
            changed_fields=data,
            action=METHOD_PUT,
            changed_by=2
        )
        
        return ok_response(
            data=rows[0],
            message=MSG_PRODUCT_UPDATED,
            status_code=HTTP_200_OK,
            method=METHOD_PUT
        )
        
    except Exception as err:
        return handle_error(err, logger)
