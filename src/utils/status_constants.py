"""
Workflow Status Constants

This module contains all workflow status IDs used across the application.
These IDs correspond to the workflow_statuses table in the database.

IMPORTANT: Do not modify these values unless the database schema changes.
"""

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


# ============================================
# STATUS MESSAGES (for API responses)
# ============================================

STATUS_MESSAGES = {
    STATUS_DRAFT: "Idea is in draft state",
    STATUS_SUBMISSION: "Idea sent to ideation stage",
    STATUS_NEED_INFO: "Additional information required",
    STATUS_ABANDONED: "Idea has been abandoned",
    STATUS_SUBMITTED: "Idea created and pending review",
    STATUS_REVIEW: "Idea under review",
    STATUS_ASSESSMENT: "Idea reviewed and ready for assessment",
    STATUS_ASSESSED: "Idea assessed and ready for harmonization",
    STATUS_STUDY_DETAIL_ADDED: "Study details added",
    STATUS_HARMONIZED_DATA: "Idea harmonized and ready for data check",
    STATUS_DATA_CHECKED: "Data validated and ready for product ranking",
    STATUS_PRODUCT_RANKED: "Product prioritization completed",
    STATUS_TA_RANKED: "TA ranking completed",
    STATUS_FUNDED: "Idea approved for funding",
    STATUS_NOT_FUNDED: "Idea not approved for funding",
    STATUS_STUDY_DRAFT: "Study/pilot is in a draft state",
    STATUS_STUDY_COMPLETED: "Study/pilot completed",
    STATUS_STUDY_NEED_INFO: "Need additional information from study/pilot",
}
