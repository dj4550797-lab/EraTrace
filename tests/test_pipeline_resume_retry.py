from eratrace.renderer.pipeline import render_project


def test_pipeline_retry_recovery_and_resume_cache(tmp_path):
    project = {
        "title": "Retry and Resume Test",
        "mode": "PREVIEW",
        "aspect": "16:9",
        "preset_id": "stick_minimal_paper",
        "audio": {"sfx_enabled": True, "bgm_path": None},
        "scenes": [
            {"id": "r1", "duration_s": 1.0, "text": "Scene one.", "camera": "DollyIn", "sfx": "chime"},
            {"id": "r2", "duration_s": 1.0, "text": "Scene two.", "camera": "Pan", "sfx": "whoosh"},
        ],
    }
    attempts = {"r2": 0}

    def fail_once(sid, attempt, _path):
        if sid == "r2" and attempt == 1:
            attempts["r2"] += 1
            raise RuntimeError("Simulated transient encoder glitch")

    out1 = tmp_path / "first.mp4"
    res1 = render_project(project, str(tmp_path), str(out1), mode="PREVIEW", retries=2, override_scene_fn=fail_once)
    assert res1["ok"] is True
    assert attempts["r2"] == 1
    assert res1["rendered_chunks"] == 2
    assert out1.exists()
    assert res1["qa"]["ok"] is True

    # Re-run with resume=True: both chunks MUST hit SHA-256 cache!
    out2 = tmp_path / "resumed.mp4"
    res2 = render_project(project, str(tmp_path), str(out2), mode="PREVIEW", resume=True)
    assert res2["ok"] is True
    assert res2["cache_hits"] == 2
    assert res2["rendered_chunks"] == 0
    assert out2.exists()
