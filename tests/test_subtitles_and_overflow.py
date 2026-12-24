from eratrace.subtitles import (
    build_cues_from_scenes,
    export_ass,
    export_srt,
    export_vtt,
    validate_cue_timings,
    wrap_caption_lines,
)


def test_subtitle_monotonic_and_exports(tmp_path):
    scenes = [
        {"text": "First spoken line testing cue timing cleanly.", "speaker": "aarav"},
        {"text": "Second line follows strictly after first.", "speaker": "maya"},
    ]
    timings = [{"start_s": 0.0, "duration_s": 2.4}, {"start_s": 2.4, "duration_s": 2.6}]
    cues = build_cues_from_scenes(scenes, timings)
    assert validate_cue_timings(cues)["ok"] is True

    srt = export_srt(cues, str(tmp_path / "out.srt"))
    vtt = export_vtt(cues, str(tmp_path / "out.vtt"))
    ass = export_ass(cues, str(tmp_path / "out.ass"))
    assert "-->" in open(srt).read()
    assert open(vtt).read().startswith("WEBVTT")
    assert "Dialogue:" in open(ass).read()


def test_text_overflow_detection():
    lines, ov = wrap_caption_lines("short clean caption", max_width_px=200, measure_fn=lambda s: len(s) * 8)
    assert ov is False
    lines2, ov2 = wrap_caption_lines("SUPERLONGUNBREAKABLETOKENEXCEEDINGBOUNDS", max_width_px=120, measure_fn=lambda s: len(s) * 10)
    assert ov2 is True
    assert len(lines2) >= 1
