import math
from eratrace.camera import CAMERA_MOVES, check_camera_bounds, evaluate_camera


def test_all_24_camera_moves_valid():
    assert len(CAMERA_MOVES) == 24
    for move in CAMERA_MOVES:
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            st = evaluate_camera(move, t)
            assert math.isfinite(st.cx) and math.isfinite(st.cy)
            assert math.isfinite(st.zoom) and st.zoom > 0.5
            assert math.isfinite(st.fov_deg) and 15.0 <= st.fov_deg <= 120.0


def test_camera_clipping_detector():
    st = evaluate_camera("CloseUp", 0.5, intensity=1.5)
    # Huge box should trigger clipping detection
    clip = check_camera_bounds(st, (0.02, 0.02, 0.98, 0.98), 1280, 720)
    assert clip["clipped"] is True
    assert len(clip["clipped_edges"]) >= 1
    # Centered compact subject box stays inside
    safe = check_camera_bounds(evaluate_camera("TwoShot", 0.5), (0.35, 0.35, 0.65, 0.75), 1280, 720)
    assert safe["clipped"] is False
