from eratrace.director import check_scene_continuity, validate_project
from eratrace.seo import build_seo_pack


def test_prop_continuity_detection():
    bad = [
        {"id": "s1", "prop": "lantern", "prop_owner": "aarav", "action": "walk"},
        {"id": "s2", "prop": "lantern", "prop_owner": "maya", "action": "walk"},
    ]
    assert check_scene_continuity(bad)["ok"] is False

    good = [
        {"id": "s1", "prop": "lantern", "prop_owner": "aarav", "action": "walk"},
        {"id": "s2", "prop": "lantern", "prop_owner": "maya", "action": "give"},
    ]
    assert check_scene_continuity(good)["ok"] is True


def test_seo_tags_within_limit():
    proj = {
        "title": "Test Video",
        "preset_id": "cartoon_sunlit_fable",
        "scenes": [{"chapter": "Intro", "duration_s": 5.0}, {"chapter": "Outro", "duration_s": 10.0}],
    }
    seo = build_seo_pack(proj, [{"start_s": 0.0, "duration_s": 5.0}, {"start_s": 5.0, "duration_s": 10.0}])
    assert len(seo["title_options"]) == 5
    assert seo["tags_char_count"] <= 500
    assert seo["chapters"][1].startswith("00:05")
    assert validate_project({**proj, "mode": "PLAN_ONLY", "aspect": "16:9"})["ok"] is True
