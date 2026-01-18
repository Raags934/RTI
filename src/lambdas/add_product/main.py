import json
import logging

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_PRODUCT_BRAND_ID_REQUIRED,
    ERR_PRODUCT_NAME_REQUIRED,
    HTTP_201_CREATED,
    METHOD_POST,
    MSG_PRODUCT_CREATED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import ok_response
from src.helpers.audit_helper import log_audit
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles POST /products - Create new product
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Validate required fields
        if not data.get("product_name"):
            raise bad_request_error(ERR_PRODUCT_NAME_REQUIRED)
        if not data.get("brand_id"):
            raise bad_request_error(ERR_PRODUCT_BRAND_ID_REQUIRED)
        
        # Build INSERT query
        cols = list(data.keys())
        vals = list(data.values())
        placeholders = ", ".join(["%s"] * len(cols))
        col_list = ", ".join(cols)
        
        insert_query = f"""
            INSERT INTO products ({col_list})
            VALUES ({placeholders})
            RETURNING product_id;
        """
        
        result = execute_query(insert_query, vals)
        product_id = result[0]["product_id"] if result else None
        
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
        product = rows[0] if rows else None
        
        # Log audit entry with all inserted fields
        if product:
            log_audit(
                entity_type="products",
                entity_id=product["product_id"],
                changed_fields=data,
                action=METHOD_POST,
                changed_by=2
            )
        
        return ok_response(
            data=product,
            message=MSG_PRODUCT_CREATED,
            status_code=HTTP_201_CREATED,
            method=METHOD_POST
        )
        
    except Exception as err:
        return handle_error(err, logger)
