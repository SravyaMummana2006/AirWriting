from types import SimpleNamespace

from main import fingers_up, get_smooth_line


def _make_landmarks(overrides=None):
    """Build 21 synthetic MediaPipe-style normalized landmarks with all fingers down."""
    # Default: all fingertips lower (larger y) than their PIP joints
    coords = [(0.5, 0.8)] * 21
    # Thumb joints: 2 (MCP), 3 (IP), 4 (TIP)
    coords[2] = (0.50, 0.70)
    coords[3] = (0.50, 0.65)
    coords[4] = (0.50, 0.60)
    # Other fingers: tip y > pip y (down in image coordinates)
    for pip, tip in [(6, 8), (10, 12), (14, 16), (18, 20)]:
        coords[pip] = (0.5, 0.5)
        coords[tip] = (0.5, 0.7)

    if overrides:
        for idx, pt in overrides.items():
            coords[idx] = pt

    return SimpleNamespace(
        landmark=[SimpleNamespace(x=x, y=y, z=0.0) for x, y in coords]
    )


def _make_handedness(label: str):
    return SimpleNamespace(classification=[SimpleNamespace(label=label)])


def test_fingers_up_right_hand_thumb_and_index():
    # Mirrored right hand: thumb extended to the right (tip.x > ip.x), index up (tip.y < pip.y)
    lm = _make_landmarks({3: (0.60, 0.65), 4: (0.68, 0.60), 6: (0.50, 0.50), 8: (0.50, 0.30)})
    assert fingers_up(lm, _make_handedness("Right")) == [1, 1, 0, 0, 0]

    # Thumb tucked inward (tip.x < ip.x) -> only index up
    lm_tucked = _make_landmarks({3: (0.60, 0.65), 4: (0.54, 0.60), 6: (0.50, 0.50), 8: (0.50, 0.30)})
    assert fingers_up(lm_tucked, "Right") == [0, 1, 0, 0, 0]


def test_fingers_up_left_hand_thumb_and_index():
    # Mirrored left hand: thumb extended to the left (tip.x < ip.x), index up
    lm = _make_landmarks({3: (0.40, 0.65), 4: (0.32, 0.60), 6: (0.50, 0.50), 8: (0.50, 0.30)})
    assert fingers_up(lm, _make_handedness("Left")) == [1, 1, 0, 0, 0]

    # Thumb tucked inward (tip.x > ip.x) -> only index up
    lm_tucked = _make_landmarks({3: (0.40, 0.65), 4: (0.46, 0.60), 6: (0.50, 0.50), 8: (0.50, 0.30)})
    assert fingers_up(lm_tucked, "Left") == [0, 1, 0, 0, 0]


def test_get_smooth_line_linear_interpolation():
    pts = get_smooth_line((0, 0), (10, 20), steps=5)
    assert pts == [(0, 0), (2, 4), (4, 8), (6, 12), (8, 16)]
