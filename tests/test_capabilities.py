from eratrace.capabilities import detect_capabilities


def test_detect_capabilities_structure():
    caps = detect_capabilities(".")
    assert caps.cpu_count >= 1
    assert caps.disk_free_gb >= 0
    assert "PLAN_ONLY" in caps.supported_modes
    d = caps.to_dict()
    assert "ffmpeg" in d and "has_pillow" in d and "missing_for_render" in d
