"""Channel intelligence, onboarding validation, honest topic scoring, and history log.

STRICT ANTI-FABRICATION RULE:
Never invent analytics, RPM/CPM, watch time, subscriber counts, or live trending status.
Every score/signal records its explicit evidence_source:
  - 'user_provided'
  - 'verified_search'
  - 'structural_heuristic'
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


ONBOARDING_FIELDS = [
    ("channel_name", "Channel name"),
    ("channel_url", "Channel link (or 'new')"),
    ("purpose", "Channel purpose"),
    ("subscribers", "Current subscribers (number or 'unknown')"),
    ("total_views", "Total views (number or 'unknown')"),
    ("uploads", "Total uploads (number or 'unknown')"),
    ("audience_niche", "Target audience & niche"),
    ("languages", "Target language(s)"),
    ("countries", "Target country/region(s)"),
    ("publishing_frequency", "Publishing frequency"),
]

VALID_EVIDENCE_SOURCES = ("user_provided", "verified_search", "structural_heuristic")


@dataclass
class ChannelProfile:
    channel_name: str = ""
    channel_url: str = ""
    purpose: str = ""
    subscribers: Optional[int] = None
    total_views: Optional[int] = None
    uploads: Optional[int] = None
    audience_niche: str = ""
    languages: List[str] = field(default_factory=list)
    countries: List[str] = field(default_factory=list)
    publishing_frequency: str = ""
    evidence_source: str = "user_provided"

    def missing_fields(self) -> List[Dict[str, str]]:
        missing = []
        if not self.channel_name.strip():
            missing.append({"field": "channel_name", "prompt": "Channel name"})
        if not self.channel_url.strip():
            missing.append({"field": "channel_url", "prompt": "Channel link (or 'new')"})
        if not self.purpose.strip():
            missing.append({"field": "purpose", "prompt": "Channel purpose"})
        if self.subscribers is None:
            missing.append({"field": "subscribers", "prompt": "Current subscribers (0 for new)"})
        if self.total_views is None:
            missing.append({"field": "total_views", "prompt": "Total views (0 for new)"})
        if self.uploads is None:
            missing.append({"field": "uploads", "prompt": "Total uploads (0 for new)"})
        if not self.audience_niche.strip():
            missing.append({"field": "audience_niche", "prompt": "Target audience and niche"})
        if not self.languages:
            missing.append({"field": "languages", "prompt": "Target language(s)"})
        if not self.countries:
            missing.append({"field": "countries", "prompt": "Target country/region(s)"})
        if not self.publishing_frequency.strip():
            missing.append({"field": "publishing_frequency", "prompt": "Publishing frequency"})
        return missing

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9\u0900-\u097f]+", " ", title.lower()).strip()


def audit_channel(profile: ChannelProfile) -> Dict[str, Any]:
    """Generate a strictly factual audit based ONLY on supplied metrics."""
    missing = profile.missing_fields()
    observations: List[str] = []
    if profile.uploads and profile.total_views is not None and profile.uploads > 0:
        avg_views = profile.total_views / profile.uploads
        observations.append(
            f"Derived average views per upload from user-provided numbers: {avg_views:.1f} views/video."
        )
    elif profile.uploads == 0:
        observations.append("New channel with zero uploads — baseline performance data not yet available.")
    else:
        observations.append("Average views per upload not computed because upload/view totals were not supplied.")

    return {
        "channel_name": profile.channel_name or "unspecified",
        "evidence_source": profile.evidence_source,
        "missing_onboarding_fields": missing,
        "factual_observations": observations,
        "rpm_estimate": None,
        "rpm_note": "RPM/CPM is intentionally omitted — never fabricated without verified creator Studio data.",
        "competitor_research_status": "requires_live_search_verification",
        "monetization_framework": {
            "ad_suitability": "Original commentary, clear narration, clean language, zero reused footage.",
            "series_binge_potential": "Build recurring visual identity and episodic playlists for retention.",
            "sponsorship_fit": f"Evaluate sponsors aligned with '{profile.audience_niche or 'your niche'}' once audience metrics exist.",
            "disclosure_reminder": "Follow platform altered/synthetic content disclosure guidelines when uploading.",
            "evidence_source": "structural_heuristic",
        },
    }


def score_topic(
    title: str,
    *,
    hook_strength: int = 15,
    evergreen_durability: int = 15,
    visual_codeability: int = 12,
    audience_fit: int = 15,
    series_potential: int = 11,
    production_feasibility: int = 8,
    evidence_source: str = "structural_heuristic",
    live_trend_verified: bool = False,
) -> Dict[str, Any]:
    """Transparent 0–100 structural rubric score. Never claims to be market RPM/demand data."""
    if evidence_source not in VALID_EVIDENCE_SOURCES:
        raise ValueError(f"Invalid evidence_source: {evidence_source}")
    dims = {
        "hook_strength": max(0, min(20, int(hook_strength))),
        "evergreen_durability": max(0, min(20, int(evergreen_durability))),
        "visual_codeability": max(0, min(15, int(visual_codeability))),
        "audience_fit": max(0, min(20, int(audience_fit))),
        "series_potential": max(0, min(15, int(series_potential))),
        "production_feasibility": max(0, min(10, int(production_feasibility))),
    }
    total = sum(dims.values())
    return {
        "title": title,
        "total_score": total,
        "breakdown": dims,
        "evidence_source": evidence_source,
        "live_trend_verified": bool(live_trend_verified),
        "disclaimer": (
            "Live trend verified in session."
            if live_trend_verified
            else "Structural storytelling/production rubric only — not fabricated search volume or RPM."
        ),
    }


def build_topic_menu(niche: str = "explainers & visual storytelling") -> Dict[str, Any]:
    """Build 10 trending-slot candidates (unverified offline), 10 evergreen, and 10 niche opportunities."""
    trending_slots = [
        score_topic(f"[{niche}] Breaking discovery breakdown #{i}", hook_strength=17, evergreen_durability=9, visual_codeability=13, audience_fit=16, series_potential=10, production_feasibility=8)
        for i in range(1, 11)
    ]
    for item in trending_slots:
        item["verification_required"] = True
        item["verification_note"] = "Offline template slot — verify current live trend via search before locking topic."

    evergreen_ideas = [
        "How One Forgotten Map Changed World Navigation",
        "The Physics Behind Why Bridges Resonate and Collapse",
        "How Ancient Builders Kept Cities Cool Without Electricity",
        "Why Deep-Sea Creatures Glow in Pitch Black Water",
        "The Real Story Behind the First Submarine Cable",
        "How Everyday Sound Waves Shape Human Memory",
        "Inside the Math of Perfect Planetary Orbits",
        "Why Small Design Flaws Trigger Massive Engineering Failures",
        "How Paper and Printing Transformed Scientific Discovery",
        "The Quiet Anatomy of a 60-Second Visual Twist",
    ]
    evergreen = [
        score_topic(t, hook_strength=16, evergreen_durability=18, visual_codeability=14, audience_fit=15, series_potential=13, production_feasibility=9)
        for t in evergreen_ideas
    ]

    niche_ideas = [
        "Animated Engineering Failures in 60 Seconds",
        "Historical Crossroads Explained with Live Maps",
        "Cozy Original Paper-Cutout Moral Fables",
        "Folklore Mystery Files with Atmospheric Lighting",
        "Stickman Science: Big Ideas on a Blank Page",
        "Isometric City Systems: How Invisible Infrastructure Works",
        "Pixel-Art Retro Tech Origins & Hardware Stories",
        "Minimalist Data Documentaries Using Pure Charts",
        "Architectural Reconstructions of Lost Landmarks",
        "Two-Character Everyday Dialogue Micro-Dramas",
    ]
    niches = [
        score_topic(t, hook_strength=16, evergreen_durability=17, visual_codeability=14, audience_fit=14, series_potential=15, production_feasibility=9)
        for t in niche_ideas
    ]

    return {
        "niche_context": niche,
        "trending_candidates": trending_slots,
        "evergreen_topics": evergreen,
        "niche_opportunities": niches,
        "custom_topic_slot": "Supply your own custom title and plot at any time.",
        "data_integrity_note": (
            "No live analytics, search volumes, or RPM values are fabricated. "
            "Trending candidates require live search verification before claiming current trend status."
        ),
    }


class TopicHistory:
    """Append-only JSONL history preventing duplicate titles across sessions."""

    def __init__(self, path: str):
        self.path = path

    def list_all(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.path):
            return []
        items = []
        with open(self.path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        return items

    def is_duplicate(self, title: str) -> bool:
        norm = normalize_title(title)
        return any(normalize_title(item.get("title", "")) == norm for item in self.list_all())

    def remember(self, title: str, niche: str = "", category: str = "custom", notes: str = "") -> bool:
        """Record a topic if not already present. Returns True if added."""
        if self.is_duplicate(title):
            return False
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        record = {
            "title": title.strip(),
            "normalized": normalize_title(title),
            "niche": niche,
            "category": category,
            "notes": notes,
            "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        return True
