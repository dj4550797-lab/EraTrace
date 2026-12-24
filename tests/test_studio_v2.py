import numpy as np
from eratrace.audio import SAMPLE_RATE
from eratrace.custom_builder import create_custom_character, create_custom_environment
from eratrace.phonemes import VISEME_SHAPES, align_phonemes_to_audio, text_to_visemes
from eratrace.presets import load_original_cast
from eratrace.renderer.documentary_v2 import render_documentary_frame
from eratrace.renderer.midcentury_2d import render_midcentury_frame
from eratrace.renderer.papercut_v2 import render_papercut_frame


def test_phoneme_viseme_extraction_and_alignment():
    vis = text_to_visemes("Maybe bright paper boats float smoothly.")
    assert len(vis) >= 6
    assert all(v in VISEME_SHAPES for v in vis)
    assert "MBP" in vis  # bilabial closure detected

    # Speech burst surrounded by silence
    sr = SAMPLE_RATE
    t = np.linspace(0, 0.5, int(sr * 0.5), endpoint=False, dtype=np.float32)
    wav = np.concatenate([np.zeros(int(sr * 0.4), dtype=np.float32), 0.7 * np.sin(2 * np.pi * 220 * t), np.zeros(int(sr * 0.4), dtype=np.float32)])
    track = align_phonemes_to_audio("hello world", wav, sr, fps=20, total_frames=26)
    assert len(track) == 26
    assert track[1]["viseme"] == "REST"
    assert track[12]["open"] > 0.15
    assert track[-1]["viseme"] == "REST"


def test_custom_character_and_environment_builders():
    ch = create_custom_character("zoya", "Zoya", outfit="kurta_vest", hair_style="ponytail", has_glasses=True, has_satchel=True)
    assert ch["char_id"] == "zoya"
    assert set(["front", "three_quarter", "side", "rear"]).issubset(ch["supported_views"])
    env = create_custom_environment("old_harbor", "Old Harbor", style="midcentury_street", time_of_day="dusk")
    assert env["env_id"] == "old_harbor"


def test_studio_v2_engines_produce_distinct_rich_frames():
    cast = load_original_cast()
    mc = render_midcentury_frame(640, 360, {"location": "boulevard", "action": "walk"}, cast, 0.5, 4.0, 5)
    pc = render_papercut_frame(640, 360, {"mood": "night_lantern", "action": "give", "prop": "lantern"}, cast, 0.5, 4.0, 5)
    dc = render_documentary_frame(640, 360, {"doc_type": "map_routes", "season": "summer"}, cast, 1.5, 4.0, 5)
    for im in (mc, pc, dc):
        assert im.size == (640, 360)
        assert float(np.std(np.asarray(im, dtype=np.float32))) > 15.0
    # Confirm genuinely distinct images (never same template!)
    assert float(np.mean(np.abs(np.asarray(mc, dtype=np.float32) - np.asarray(pc, dtype=np.float32)))) > 25.0
    assert float(np.mean(np.abs(np.asarray(pc, dtype=np.float32) - np.asarray(dc, dtype=np.float32)))) > 25.0
