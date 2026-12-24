import os
from eratrace.channel import ChannelProfile, TopicHistory, audit_channel, build_topic_menu, score_topic


def test_channel_onboarding_missing_and_anti_fabrication():
    empty = ChannelProfile()
    assert len(empty.missing_fields()) >= 8
    audit = audit_channel(empty)
    assert audit["rpm_estimate"] is None
    assert "never fabricated" in audit["rpm_note"].lower()


def test_channel_audit_derives_only_supplied_metrics():
    p = ChannelProfile(
        channel_name="TestLab",
        channel_url="new",
        purpose="Education",
        subscribers=100,
        total_views=5000,
        uploads=10,
        audience_niche="Science",
        languages=["en"],
        countries=["IN"],
        publishing_frequency="2/week",
    )
    assert p.missing_fields() == []
    audit = audit_channel(p)
    assert any("500.0 views/video" in obs for obs in audit["factual_observations"])


def test_topic_menu_counts_and_unverified_trending():
    menu = build_topic_menu("science")
    assert len(menu["trending_candidates"]) == 10
    assert len(menu["evergreen_topics"]) == 10
    assert len(menu["niche_opportunities"]) == 10
    assert all(t["verification_required"] is True for t in menu["trending_candidates"])
    assert all(t["live_trend_verified"] is False for t in menu["trending_candidates"])


def test_topic_scoring_bounds():
    sc = score_topic("Bounds Test", hook_strength=99, evergreen_durability=-5)
    assert sc["breakdown"]["hook_strength"] == 20
    assert sc["breakdown"]["evergreen_durability"] == 0
    assert 0 <= sc["total_score"] <= 100


def test_topic_history_deduplication(tmp_path):
    log = tmp_path / "topics.jsonl"
    hist = TopicHistory(str(log))
    assert hist.remember("How Bridges Resonate") is True
    assert hist.remember("how bridges resonate!!!") is False
    assert len(hist.list_all()) == 1
