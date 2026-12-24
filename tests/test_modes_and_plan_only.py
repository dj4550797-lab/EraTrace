from eratrace.renderer.pipeline import render_project


def test_plan_only_never_renders(tmp_path):
    project = {
        "title": "Plan Only Check",
        "mode": "PLAN_ONLY",
        "aspect": "16:9",
        "preset_id": "cartoon_sunlit_fable",
        "scenes": [
            {"id": "s1", "duration_s": 3.0, "text": "Must never render.", "camera": "DollyIn"}
        ],
    }
    out_mp4 = tmp_path / "should_not_exist.mp4"
    res = render_project(project, str(tmp_path), str(out_mp4), mode="PLAN_ONLY")
    assert res["ok"] is True
    assert res["rendered"] is False
    assert res["mode"] == "PLAN_ONLY"
    assert not out_mp4.exists()
    assert list(tmp_path.glob("*.mp4")) == []
