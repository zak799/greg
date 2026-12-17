import greg.eye.eye as eye_module


def test_generate_eye_has_expected_row_count_and_ansi_reset():
    frame = eye_module.generate_eye()

    rows = frame.split("\r\n")
    assert len(rows) == len(eye_module.NORMALISED_Y)
    assert frame.endswith("\033[0m")
    assert "\033[38;2;" in frame


def test_generate_eye_accepts_closed_blink_and_custom_palette():
    custom_inner = (1, 2, 3)
    custom_mid = (4, 5, 6)
    custom_outer = (7, 8, 9)

    frame = eye_module.generate_eye(
        blink=0.0,
        pupil_scale=0.5,
        iris_inner=custom_inner,
        iris_mid=custom_mid,
        iris_outer=custom_outer,
    )

    assert len(frame.split("\r\n")) == 36


def test_set_eye_color_updates_all_iris_colors(monkeypatch):
    monkeypatch.setattr(eye_module, "IRIS_INNER", (0, 0, 0))
    monkeypatch.setattr(eye_module, "IRIS_MID", (0, 0, 0))
    monkeypatch.setattr(eye_module, "IRIS_OUTER", (0, 0, 0))

    inner, mid, outer = eye_module.set_eye_color("2")

    assert inner == (130, 175, 100)
    assert mid == (45, 105, 65)
    assert outer == tuple(int(channel * 0.55) for channel in mid)


def test_set_eye_color_ignores_unknown_choice(monkeypatch):
    monkeypatch.setattr(eye_module, "IRIS_INNER", (1, 2, 3))
    monkeypatch.setattr(eye_module, "IRIS_MID", (4, 5, 6))
    monkeypatch.setattr(eye_module, "IRIS_OUTER", (7, 8, 9))

    assert eye_module.set_eye_color("unknown") == ((1, 2, 3), (4, 5, 6), (7, 8, 9))


def test_set_eye_color_rgb_uses_shaded_variants(monkeypatch):
    monkeypatch.setattr(eye_module, "IRIS_INNER", (0, 0, 0))
    monkeypatch.setattr(eye_module, "IRIS_MID", (0, 0, 0))
    monkeypatch.setattr(eye_module, "IRIS_OUTER", (0, 0, 0))

    inner, mid, outer = eye_module.set_eye_color_rgb((200, 150, 100))

    assert inner == (200, 150, 100)
    assert mid == (140, 105, 70)
    assert outer == (80, 60, 40)
