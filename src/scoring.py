"""Scoring and recommendation logic for leads/accounts."""

from __future__ import annotations

from dataclasses import asdict
from typing import Dict, List, Tuple

from src.config import HOT_THRESHOLD, WARM_THRESHOLD, ScoringWeights


def _safe_bool(value: object) -> bool:
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def _safe_int(value: object, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _score_row(row: Dict[str, object], weights: ScoringWeights) -> Tuple[int, Dict[str, int]]:
    reasons: Dict[str, int] = {}

    if _safe_bool(row.get("visited_pricing_page", False)):
        reasons["visited_pricing_page"] = weights.pricing_page_visit

    if _safe_bool(row.get("requested_demo", False)):
        reasons["requested_demo"] = weights.demo_request

    content_downloads = _safe_int(row.get("content_downloads", 0))
    if content_downloads > 0:
        reasons["content_downloads"] = min(3, content_downloads) * weights.content_download

    email_clicks = _safe_int(row.get("email_clicks", 0))
    if email_clicks > 0:
        reasons["email_clicks"] = min(4, email_clicks) * weights.email_engagement

    icp_tier = str(row.get("icp_tier", "")).upper()
    if icp_tier == "A":
        reasons["icp_tier_A"] = weights.icp_fit
    elif icp_tier == "B":
        reasons["icp_tier_B"] = int(weights.icp_fit * 0.6)

    if str(row.get("company_size_band", "")).lower() in {"mid-market", "enterprise"}:
        reasons["company_size_fit"] = weights.company_size_fit

    if _safe_bool(row.get("tech_stack_match", False)):
        reasons["tech_stack_match"] = weights.tech_stack_fit

    if _safe_bool(row.get("unsubscribed", False)):
        reasons["unsubscribed"] = weights.unsubscribed

    if _safe_int(row.get("last_30d_events", 0)) < 2:
        reasons["low_recent_activity"] = weights.low_activity_penalty

    return sum(reasons.values()), reasons


def segment_from_score(score: int) -> str:
    if score >= HOT_THRESHOLD:
        return "Hot"
    if score >= WARM_THRESHOLD:
        return "Warm"
    return "Cold"


def action_for_segment(segment: str) -> str:
    return {
        "Hot": "Assign AE for immediate outreach and personalized demo.",
        "Warm": "Start 10-day multichannel sequence and monitor engagement.",
        "Cold": "Enroll in nurture campaign and revisit in 30 days.",
    }[segment]


def score_leads(rows: List[Dict[str, object]], weights: ScoringWeights | None = None) -> List[Dict[str, object]]:
    weights = weights or ScoringWeights()
    scored: List[Dict[str, object]] = []

    for row in rows:
        score, breakdown = _score_row(row, weights)
        segment = segment_from_score(score)
        enriched = dict(row)
        enriched["score"] = score
        enriched["score_breakdown"] = breakdown
        enriched["segment"] = segment
        enriched["recommended_action"] = action_for_segment(segment)
        enriched["weights_snapshot"] = asdict(weights)
        scored.append(enriched)

    return scored
