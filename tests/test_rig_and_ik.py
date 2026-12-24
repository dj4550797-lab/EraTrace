import math
from eratrace.rig import compute_facial_rig, solve_pose, solve_two_bone_ik, verify_pose_invariants


def test_two_bone_ik_extreme_targets():
    for target in [(0.0, 0.0), (500.0, 500.0), (-200.0, 0.0), (10.0, 15.0)]:
        mid, end = solve_two_bone_ik((0.0, 0.0), target, 30.0, 25.0)
        assert math.isfinite(mid[0]) and math.isfinite(mid[1])
        assert math.isfinite(end[0]) and math.isfinite(end[1])
        l1 = math.hypot(mid[0], mid[1])
        l2 = math.hypot(end[0] - mid[0], end[1] - mid[1])
        assert abs(l1 - 30.0) < 0.25
        assert abs(l2 - 25.0) < 0.25


def test_all_actions_preserve_limb_lengths():
    actions = ["idle", "walk", "run", "wave", "point", "talk", "hold", "give", "take", "jump", "react", "sit", "kneel"]
    for act in actions:
        for t in (0.0, 0.17, 0.42, 0.68, 0.95, 1.3):
            pose = solve_pose(act, t, scale=1.2, facing=1)
            res = verify_pose_invariants(pose)
            assert res["ok"], f"{act}@{t} failed: {res}"
            assert len(pose.scarf_trail) == 5


def test_facial_rig_emotions_and_blink():
    seen_blink = False
    for i in range(60):
        f = compute_facial_rig("happy", i * 0.1, lip_open=0.5, seed=0)
        assert 0.0 <= f.blink <= 1.0
        assert 0.0 <= f.mouth_open <= 1.0
        if f.blink > 0.5:
            seen_blink = True
    assert seen_blink
