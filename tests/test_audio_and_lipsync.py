import numpy as np
from eratrace.audio import SAMPLE_RATE, compute_lipsync_curve, mix_audio_tracks, synthesize_sfx


def test_all_procedural_sfx_safe():
    kinds = ["whoosh", "paper_rustle", "footstep", "rain_ambience", "wind_ambience", "impact", "chime", "riser", "heartbeat"]
    for k in kinds:
        sig = synthesize_sfx(k, duration_s=0.4)
        assert sig.size > 100
        assert np.all(np.isfinite(sig))
        assert float(np.max(np.abs(sig))) <= 0.99


def test_lipsync_envelope_tracks_speech_vs_silence():
    sr = SAMPLE_RATE
    silence = np.zeros(int(sr * 0.5), dtype=np.float32)
    t = np.linspace(0, 0.5, int(sr * 0.5), endpoint=False, dtype=np.float32)
    speech = 0.6 * np.sin(2 * np.pi * 240.0 * t)
    wav = np.concatenate([silence, speech, silence])
    curve = compute_lipsync_curve(wav, sr, fps=20, total_frames=30)
    assert len(curve) == 30
    assert curve[2]["open"] < 0.1
    assert curve[15]["open"] > 0.5
    assert curve[27]["open"] < 0.15


def test_mix_audio_without_bgm_or_voice(tmp_path):
    out = tmp_path / "silent_sfx.wav"
    res = mix_audio_tracks(str(out), total_duration_s=1.2, voice_path=None, bgm_path=None, sfx_events=[(0.2, "chime", 0.4, 0.3)])
    assert out.exists() and out.stat().st_size > 1000
    assert res == str(out)
