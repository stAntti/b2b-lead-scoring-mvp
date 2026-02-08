"""Configuration values for scoring and segmentation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScoringWeights:
    """Simple, explainable weighted scoring model."""

    # Inbound intent signals
    pricing_page_visit: int = 20
    demo_request: int = 30
    content_download: int = 8
    email_engagement: int = 12

    # Outbound/account fit signals
    icp_fit: int = 20
    company_size_fit: int = 10
    tech_stack_fit: int = 10

    # Negative signals
    unsubscribed: int = -30
    low_activity_penalty: int = -10


# Segment thresholds
HOT_THRESHOLD = 70
WARM_THRESHOLD = 45
