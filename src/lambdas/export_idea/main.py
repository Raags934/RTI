import json
import logging
import io
from datetime import datetime

import pandas as pd

from src.utils.constants import (
    ERR_BODY_REQUIRED,
    ERR_INVALID_JSON,
    ERR_THERAPEUTIC_AREA_IDS_REQUIRED,
    HTTP_200_OK,
    METHOD_POST,
    MSG_IDEA_EXPORTED
)
from src.helpers.errors import bad_request_error, handle_error
from src.helpers.http import binary_response
from src.utils.db_connection_env import execute_query

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    """
    Handles export of ideas to Excel file based on therapeutic area IDs.
    Input: Array of therapeutic area IDs (ta_id)
    Output: Excel file with ideas data (ta_id replaced with ta_name)
    """
    try:
        logger.info("Incoming event: %s", json.dumps(event))
        
        method = event.get("httpMethod")
        if method != "POST":
            raise bad_request_error(f"Method {method} not allowed. Only POST is supported.")
        
        body_str = event.get("body")
        if not body_str:
            raise bad_request_error(ERR_BODY_REQUIRED)
        
        try:
            data = json.loads(body_str)
        except json.JSONDecodeError:
            raise bad_request_error(ERR_INVALID_JSON)
        
        # Validate required fields
        ids = data.get("id")
        if not ids:
            raise bad_request_error(ERR_THERAPEUTIC_AREA_IDS_REQUIRED)
        
        if not isinstance(ids, list) or len(ids) == 0:
            raise bad_request_error("id must be a non-empty array")
        
        # Validate all items are integers
        try:
            ids = [int(ta_id) for ta_id in ids]
        except (ValueError, TypeError):
            raise bad_request_error("All id values must be valid integers")
        
        # Get ideas based on therapeutic area IDs
        logger.info("Exporting ideas for id: %s", ids)
        ideas_data = get_ideas_by_ta_ids(ids)
        
        
        # Generate Excel file
        excel_file = generate_excel(ideas_data)
        
        # Return Excel file as base64 encoded response
        return create_excel_response(excel_file)
        
    except Exception as err:
        return handle_error(err, logger)


def get_ideas_by_ta_ids(ta_ids):
    """
    Query ideas based on therapeutic area IDs.
    Returns ideas with ta_name instead of ta_id.
    """
    # Create placeholders for IN clause
    placeholders = ", ".join(["%s"] * len(ta_ids))
    
    query = f"""
        SELECT
            i.idea_id,
            i.idea_uid,
            i.rti_year,
            i.product_type,
            i.origin_request,
            i.strategic_rationale,
            i.monadic_or_comparative,
            i.target_aspirational_claim,
            i.research_proposal,
            i.launch_claim,
            i.rti_unique_id,
            i.pos,
            i.pos_reasons,
            i.ranking_brand,
            i.ranking_franchise,
            i.funding_status,
            i.funding_source,
            i.created_at,
            i.updated_at,
            
            -- Therapeutic Area Name (replacing ta_id)
            ta.ta_name AS therapeutic_area_name,
            
            -- Franchise
            f.franchise_name,
            f.franchise_code,
            
            -- Brand
            b.brand_name,
            
            -- Product
            p.product_name,
            
            -- Stage
            ws.stage_name,
            
            -- Status
            wst.status_name,
            wst.pending_with,
            
            -- Research Pathway
            rp.pathway_name AS research_pathway_name,
            
            -- Created By
            cu.name AS created_by_name,
            cu.email AS created_by_email,
            
            -- Updated By
            uu.name AS updated_by_name,
            uu.email AS updated_by_email
            
        FROM ideas i
        
        -- Join therapeutic areas to filter by ta_id
        INNER JOIN therapeutic_areas ta ON ta.ta_id = i.ta_id
        
        -- Other joins
        LEFT JOIN franchises f ON f.franchise_id = i.franchise_id
        LEFT JOIN brands b ON b.brand_id = i.brand_id
        LEFT JOIN products p ON p.product_id = i.product_id
        LEFT JOIN workflow_stages ws ON ws.stage_id = i.stage_id
        LEFT JOIN workflow_statuses wst ON wst.status_id = i.status_id
        LEFT JOIN research_pathways rp ON rp.pathway_id = i.pathway_id
        LEFT JOIN users cu ON cu.user_id = i.created_by
        LEFT JOIN users uu ON uu.user_id = i.updated_by
        
        WHERE
            i.ta_id IN ({placeholders})
            AND i.flag_soft_lock = FALSE
            AND ta.flag_soft_lock = FALSE
        
        ORDER BY ta.ta_name, i.idea_id DESC;
    """
    
    rows = execute_query(query, ta_ids) or []
    
    logger.info(f"Found {len(rows)} ideas for ta_ids: {ta_ids}")
    
    return rows


def generate_excel(ideas_data):
    """
    Generate Excel file from ideas data.
    Returns bytes of Excel file.
    """
    if not ideas_data:
        # Create empty DataFrame with expected columns
        df = pd.DataFrame(columns=[
            'Idea ID', 'Idea UID', 'RTI Year', 'Product Type', 'Origin Request',
            'Strategic Rationale', 'Monadic or Comparative', 'Target Aspirational Claim',
            'Research Proposal', 'Launch Claim', 'RTI Unique ID', 'POS', 'POS Reasons',
            'Ranking Brand', 'Ranking Franchise', 'Funding Status', 'Funding Source',
            'Therapeutic Area Name', 'Franchise Name', 'Franchise Code', 'Brand Name',
            'Product Name', 'Stage Name', 'Status Name', 'Pending With',
            'Research Pathway Name', 'Created By Name', 'Created By Email',
            'Updated By Name', 'Updated By Email', 'Created At', 'Updated At'
        ])
    else:
        # Convert to DataFrame
        df = pd.DataFrame(ideas_data)
        
        # Rename columns to be more readable
        column_mapping = {
            'idea_id': 'Idea ID',
            'idea_uid': 'Idea UID',
            'rti_year': 'RTI Year',
            'product_type': 'Product Type',
            'origin_request': 'Origin Request',
            'strategic_rationale': 'Strategic Rationale',
            'monadic_or_comparative': 'Monadic or Comparative',
            'target_aspirational_claim': 'Target Aspirational Claim',
            'research_proposal': 'Research Proposal',
            'launch_claim': 'Launch Claim',
            'rti_unique_id': 'RTI Unique ID',
            'pos': 'POS',
            'pos_reasons': 'POS Reasons',
            'ranking_brand': 'Ranking Brand',
            'ranking_franchise': 'Ranking Franchise',
            'funding_status': 'Funding Status',
            'funding_source': 'Funding Source',
            'therapeutic_area_name': 'Therapeutic Area Name',
            'franchise_name': 'Franchise Name',
            'franchise_code': 'Franchise Code',
            'brand_name': 'Brand Name',
            'product_name': 'Product Name',
            'stage_name': 'Stage Name',
            'status_name': 'Status Name',
            'pending_with': 'Pending With',
            'research_pathway_name': 'Research Pathway Name',
            'created_by_name': 'Created By Name',
            'created_by_email': 'Created By Email',
            'updated_by_name': 'Updated By Name',
            'updated_by_email': 'Updated By Email',
            'created_at': 'Created At',
            'updated_at': 'Updated At'
        }
        
        # Rename columns that exist
        df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
        
        # Reorder columns to match expected order
        expected_columns = [
            'Idea ID', 'Idea UID', 'RTI Year', 'Product Type', 'Origin Request',
            'Strategic Rationale', 'Monadic or Comparative', 'Target Aspirational Claim',
            'Research Proposal', 'Launch Claim', 'RTI Unique ID', 'POS', 'POS Reasons',
            'Ranking Brand', 'Ranking Franchise', 'Funding Status', 'Funding Source',
            'Therapeutic Area Name', 'Franchise Name', 'Franchise Code', 'Brand Name',
            'Product Name', 'Stage Name', 'Status Name', 'Pending With',
            'Research Pathway Name', 'Created By Name', 'Created By Email',
            'Updated By Name', 'Updated By Email', 'Created At', 'Updated At'
        ]
        
        # Ensure all expected columns exist (add missing ones as empty)
        for col in expected_columns:
            if col not in df.columns:
                df[col] = None
        
        # Reorder columns
        df = df[expected_columns]
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Ideas')
        
        # Auto-adjust column widths
        worksheet = writer.sheets['Ideas']
        for idx, col in enumerate(df.columns, 1):
            max_length = max(
                df[col].astype(str).map(len).max() if not df[col].empty else 0,
                len(str(col))
            )
            # Set a reasonable max width
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = adjusted_width
    
    output.seek(0)
    return output.getvalue()


def create_excel_response(excel_bytes):
    """
    Create HTTP response with Excel file using centralized binary_response helper.
    """
    # Generate filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"ideas_export_{timestamp}.xlsx"
    
    # Use centralized binary_response helper
    return binary_response(
        file_bytes=excel_bytes,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
        status_code=HTTP_200_OK,
        method=METHOD_POST
    )


if __name__ == "__main__":
    # Simulate API Gateway proxy POST /export-idea
    event = {
        "resource": "/export-idea",
        "path": "/export-idea",
        "httpMethod": "POST",
        "headers": {"Content-Type": "application/json"},
        "requestContext": {"requestId": "local-abc-123", "stage": "dev"},
        "body": json.dumps({
            "id": [1, 2]
        }),
        "isBase64Encoded": False,
    }
    response = lambda_handler(event, context=None)
    print(f"Status Code: {response['statusCode']}")
    print(f"Headers: {response['headers']}")
    print(f"Body length: {len(response['body'])} characters (base64 encoded)")
    
    # Optionally save to file for testing
    if response['statusCode'] == 200:
        import base64
        decoded = base64.b64decode(response['body'])
        with open("test_export.xlsx", "wb") as f:
            f.write(decoded)
        print("Excel file saved as test_export.xlsx")

