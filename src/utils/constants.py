"""
Centralized constants for Lambda functions.

This module contains all hard-coded values used across Lambda functions including:
- HTTP status codes
- HTTP methods
- Success messages
- Error messages
- Validation messages
"""

HTTP_200_OK = 200
HTTP_201_CREATED = 201
HTTP_400_BAD_REQUEST = 400
HTTP_404_NOT_FOUND = 404
HTTP_500_INTERNAL_SERVER_ERROR = 500


METHOD_GET = "GET"
METHOD_POST = "POST"
METHOD_PUT = "PUT"
METHOD_DELETE = "DELETE"
METHOD_PATCH = "PATCH"

ERR_BODY_REQUIRED = "Request body is required"
ERR_INVALID_JSON = "Invalid JSON body"
ERR_NO_UPDATE_FIELDS = "No fields provided for update"

def get_method_not_allowed_error(method):
    """Generate method not allowed error message."""
    return f"Method {method} not allowed"

MSG_IDEA_CREATED = "Idea created successfully"
MSG_IDEA_UPDATED = "Idea updated successfully"
MSG_IDEA_DELETED = "Idea delete successfully"

ERR_IDEA_ID_REQUIRED = "Idea_id is required"
ERR_IDEA_NOT_FOUND = "Idea not found"


MSG_FRANCHISE_CREATED = "Franchise created successfully"
MSG_FRANCHISE_UPDATED = "Franchise updated successfully"
MSG_FRANCHISE_DELETED = "Franchise deleted successfully"

ERR_FRANCHISE_ID_REQUIRED = "Franchise ID is required"
ERR_FRANCHISE_NAME_REQUIRED = "franchise_name is required"
ERR_FRANCHISE_CODE_REQUIRED = "franchise_code is required"
ERR_FRANCHISE_NOT_FOUND = "Franchise not found"
 
MSG_BRAND_CREATED = "Brand created successfully"
MSG_BRAND_UPDATED = "Brand updated successfully"
MSG_BRAND_DELETED = "Brand deleted successfully"

ERR_BRAND_ID_REQUIRED = "Brand ID is required"
ERR_BRAND_NAME_REQUIRED = "brand_name is required"
ERR_BRAND_TA_ID_REQUIRED = "ta_id is required"
ERR_BRAND_NOT_FOUND = "Brand not found"

MSG_PRODUCT_CREATED = "Product created successfully"
MSG_PRODUCT_UPDATED = "Product updated successfully"
MSG_PRODUCT_DELETED = "Product deleted successfully"

ERR_PRODUCT_ID_REQUIRED = "Product ID is required"
ERR_PRODUCT_NAME_REQUIRED = "product_name is required"
ERR_PRODUCT_BRAND_ID_REQUIRED = "brand_id is required"
ERR_PRODUCT_NOT_FOUND = "Product not found"


MSG_THERAPEUTIC_AREA_CREATED = "Therapeutic area created successfully"
MSG_THERAPEUTIC_AREA_UPDATED = "Therapeutic area updated successfully"
MSG_THERAPEUTIC_AREA_DELETED = "Therapeutic area deleted successfully"

ERR_THERAPEUTIC_AREA_ID_REQUIRED = "Therapeutic area ID is required"
ERR_THERAPEUTIC_AREA_NAME_REQUIRED = "ta_name is required"
ERR_THERAPEUTIC_AREA_FRANCHISE_ID_REQUIRED = "franchise_id is required"
ERR_THERAPEUTIC_AREA_NOT_FOUND = "Therapeutic area not found"


MSG_FUNCTION_CREATED = "Function created successfully"
MSG_FUNCTION_UPDATED = "Function updated successfully"
MSG_FUNCTION_DELETED = "Function deleted successfully"

ERR_FUNCTION_ID_REQUIRED = "Function ID is required"
ERR_FUNCTION_NAME_REQUIRED = "function_name is required"
ERR_FUNCTION_NOT_FOUND = "Function not found"


MSG_RESEARCH_PATHWAY_CREATED = "Research pathway created successfully"
MSG_RESEARCH_PATHWAY_UPDATED = "Research pathway updated successfully"
MSG_RESEARCH_PATHWAY_DELETED = "Research pathway deleted successfully"

ERR_RESEARCH_PATHWAY_ID_REQUIRED = "Research pathway ID is required"
ERR_RESEARCH_PATHWAY_NAME_REQUIRED = "pathway_name is required"
ERR_RESEARCH_PATHWAY_NOT_FOUND = "Research pathway not found"

MSG_DROPDOWN_VALUE_CREATED = "Dropdown value created successfully"
MSG_DROPDOWN_VALUE_UPDATED = "Dropdown value updated successfully"
MSG_DROPDOWN_VALUE_DELETED = "Dropdown value deleted successfully"

ERR_DROPDOWN_VALUE_ID_REQUIRED = "Dropdown value ID is required"

MSG_IDEA_EXPORTED = "Ideas exported successfully"
ERR_THERAPEUTIC_AREA_IDS_REQUIRED = "id array is required"
ERR_DROPDOWN_VALUE_TYPE_ID_REQUIRED = "type_id is required"
ERR_DROPDOWN_VALUE_LABEL_REQUIRED = "value_label is required"
ERR_DROPDOWN_VALUE_NOT_FOUND = "Dropdown value not found"


ERR_FLAG_SOFT_LOCK_INVALID = "flag_soft_lock must be True or False"
ERR_IS_ACTIVE_INVALID = "is_active must be True or False"

# Additional error messages
ERR_EMAIL_REQUIRED = "email is required"
ERR_FUNCTION_TYPE_REQUIRED = "function_type is required"
ERR_FUNCTION_DESCRIPTION_REQUIRED = "description is required"

# Comment messages
MSG_COMMENT_CREATED = "Comment created successfully"
MSG_COMMENT_UPDATED = "Comment updated successfully"
MSG_COMMENT_DELETED = "Comment deleted successfully"

# Comment errors
ERR_COMMENT_ID_REQUIRED = "Comment ID is required"
ERR_COMMENT_TEXT_REQUIRED = "comment_text is required"
ERR_ENTITY_TYPE_REQUIRED = "entity_type is required"
ERR_ENTITY_ID_REQUIRED = "entity_id is required"
ERR_COMMENTED_BY_REQUIRED = "commented_by is required"
ERR_STAGE_ID_REQUIRED = "stage_id is required"
ERR_COMMENT_NOT_FOUND = "Comment not found"
ERR_INVALID_ENTITY_TYPE = "entity_type must be 'ideas' or 'study_details'"

# Study Details messages
MSG_STUDY_CREATED = "Study detail created successfully"
MSG_STUDY_UPDATED = "Study detail updated successfully"
MSG_STUDY_COMPLETED = "Study detail completed successfully"
MSG_STUDY_DELETED = "Study detail deleted successfully"

# Study Details errors
ERR_STUDY_ID_REQUIRED = "Study ID is required"
ERR_STUDY_NOT_FOUND = "Study detail not found"
ERR_INVALID_STUDY_TYPE = "study_type must be 'Pilot' or 'Study'"
ERR_INVALID_STATUS = "status must be one of 'Open', 'On Hold', 'Completed', or 'Draft'"

# Study Details workflow messages
MSG_STUDY_DRAFT_CREATED = "Study detail draft created successfully"
MSG_STUDY_NEED_INFO = "Study detail marked as needing more information"

# Email messages
MSG_EMAIL_SENT = "Email sent successfully"

# Email errors
ERR_EMAIL_INVALID = "Invalid email address format"
ERR_EMAIL_SUBJECT_REQUIRED = "Email subject is required"
ERR_EMAIL_BODY_REQUIRED = "Email body is required"
ERR_EMAIL_SEND_FAILED = "Failed to send email"
ERR_EMAIL_TO_REQUIRED = "Recipient email address is required"
ERR_EMAIL_CONFIG_MISSING = "Email service configuration is missing"
ERR_EMAIL_AUTH_FAILED = "Email service authentication failed"
ERR_EMAIL_SERVICE_UNAVAILABLE = "Email service is temporarily unavailable"
ERR_EMAIL_RECIPIENT_REJECTED = "Email recipient address was rejected"

# Function Membership messages
MSG_FUNCTION_MEMBERSHIP_CREATED = "Function membership created successfully"
MSG_FUNCTION_MEMBERSHIP_DELETED = "Function membership deleted successfully"

# Function Membership errors
ERR_FUNCTION_MEMBERSHIP_FUNCTION_ID_REQUIRED = "function_id is required"
ERR_FUNCTION_MEMBERSHIP_USER_ID_REQUIRED = "user_id is required"
ERR_FUNCTION_MEMBERSHIP_ASSIGNED_BY_REQUIRED = "assigned_by is required"
ERR_FUNCTION_MEMBERSHIP_DEASSIGNED_BY_REQUIRED = "deassigned_by is required"
ERR_FUNCTION_MEMBERSHIP_NOT_FOUND = "Function membership not found"

# User Roles messages
MSG_USER_ROLE_CREATED = "User role created successfully"
MSG_USER_ROLE_DELETED = "User role deleted successfully"

# User Roles errors
ERR_USER_ROLE_USER_ID_REQUIRED = "user_id is required"
ERR_USER_ROLE_ROLE_ID_REQUIRED = "role_id is required"
ERR_USER_ROLE_ASSIGNED_BY_REQUIRED = "assigned_by is required"
ERR_USER_ROLE_DEASSIGNED_BY_REQUIRED = "deassigned_by is required"
ERR_USER_ROLE_NOT_FOUND = "User role not found"

# User Therapeutic Areas messages
MSG_USER_THERAPEUTIC_AREA_CREATED = "User therapeutic area created successfully"
MSG_USER_THERAPEUTIC_AREA_DELETED = "User therapeutic area deleted successfully"

# User Therapeutic Areas errors
ERR_USER_THERAPEUTIC_AREA_USER_ID_REQUIRED = "user_id is required"
ERR_USER_THERAPEUTIC_AREA_TA_ID_REQUIRED = "ta_id is required"
ERR_USER_THERAPEUTIC_AREA_ASSIGNED_BY_REQUIRED = "assigned_by is required"
ERR_USER_THERAPEUTIC_AREA_DEASSIGNED_BY_REQUIRED = "deassigned_by is required"
ERR_USER_THERAPEUTIC_AREA_NOT_FOUND = "User therapeutic area not found"

# Workflow messages
MSG_IDEA_DRAFT_CREATED = "Draft idea created successfully"
MSG_IDEA_REVIEWED = "Idea reviewed successfully"
MSG_IDEA_ASSESSED = "Idea assessed successfully"
MSG_IDEA_HARMONIZED = "Idea harmonization completed successfully"
MSG_IDEA_DATA_CHECKER = "Data checker completed successfully"
MSG_IDEA_PRODUCT_PRIORITIZED = "Product prioritization completed successfully"
MSG_IDEA_PRODUCT_PRIORITIZED_UPDATED = "Product prioritization updated successfully"
MSG_IDEA_TA_PRIORITIZED = "TA prioritization completed successfully"
MSG_IDEA_TA_PRIORITIZED_UPDATED = "TA prioritization updated successfully"
MSG_IDEA_FUNDING_UPDATED = "Idea funding updated successfully"
MSG_IDEA_NOT_FUNDED = "Idea marked as not funded"
MSG_IDEA_NEED_INFO = "Idea marked as needing more information"
MSG_IDEA_ABANDONED = "Idea abandoned successfully"
MSG_IDEA_RESET = "Idea reset successfully"

# Workflow errors
ERR_STATUS_ID_REQUIRED = "status_id is required"
ERR_POS_REQUIRED = "pos is required"
ERR_POS_REASONS_REQUIRED = "pos_reasons is required"
ERR_RANKING_BRAND_REQUIRED = "ranking_brand is required"
ERR_RANKING_FRANCHISE_REQUIRED = "ranking_franchise is required"
ERR_VALUE_ID_REQUIRED = "value_id is required"
ERR_VALUE_NOT_FOUND = "Dropdown value not found"
ERR_IDEAS_ARRAY_REQUIRED = "ideas array is required"
ERR_LOCKED_FIELD_REQUIRED = "locked field is required"
ERR_DUPLICATE_RANKING = "Duplicate ranking found in ideas array"

# Workflow Activity Action Types
ACTION_STATUS_CHANGE = "status_change"
ACTION_APPROVAL = "approval"
ACTION_REJECTION = "rejection"

# Notification events
EVENT_IDEA_SUBMITTED = "IDEA_SUBMITTED"
EVENT_IDEA_APPROVED = "IDEA_APPROVED"
EVENT_IDEA_REJECTED = "IDEA_REJECTED"
EVENT_IDEA_DELETED = "IDEA_DELETED"
EVENT_COMMENT_ADDED = "COMMENT_ADDED"
EVENT_IDEA_STATUS_UPDATE = "IDEA_STATUS_UPDATE"

# Notification messages
MSG_NOTIFICATION_SENT = "Notification sent successfully"

# Notification errors
ERR_NOTIFICATION_TEMPLATE_NOT_FOUND = "Notification template not found for event"
ERR_USER_NOT_FOUND = "User not found"
ERR_NOTIFICATION_FAILED = "Failed to send notification"

# ============================================
# IDEA WORKFLOW STATUSES (status_id 1-15)
# ============================================

# Draft and Submission Statuses
STATUS_DRAFT = 1                    # Idea is in draft state
STATUS_SUBMISSION = 2               # Idea sent to ideation stage (Reset state)
STATUS_NEED_INFO = 3                # Additional information required
STATUS_ABANDONED = 4                # Idea has been abandoned
STATUS_SUBMITTED = 5                # Idea created and pending review

# Review and Assessment Statuses
STATUS_REVIEW = 6                   # Idea under review
STATUS_ASSESSMENT = 7               # Idea reviewed and ready for assessment
STATUS_ASSESSED = 8                 # Idea assessed and ready for harmonization
STATUS_STUDY_DETAIL_ADDED = 9       # Study details added

# Harmonization and Data Check Statuses
STATUS_HARMONIZED_DATA = 10         # Idea harmonized and ready for data check
STATUS_DATA_CHECKED = 11            # Data validated and ready for product ranking

# Prioritization Statuses
STATUS_PRODUCT_RANKED = 12          # Product prioritization completed
STATUS_TA_RANKED = 13               # TA ranking completed

# Funding Statuses
STATUS_FUNDED = 14                  # Idea approved for funding
STATUS_NOT_FUNDED = 15              # Idea not approved for funding

# ============================================
# STUDY DETAIL STATUSES (status_id 16-18)
# ============================================

STATUS_STUDY_DRAFT = 16             # Study/pilot is in a draft state
STATUS_STUDY_COMPLETED = 17         # Study/pilot completed
STATUS_STUDY_NEED_INFO = 18         # Need additional information from study/pilot