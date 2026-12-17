from greg.utils.config import MOUSE_RE


def test_mouse_regex_matches_move_and_press_events():
    move = MOUSE_RE.findall("\033[<0;44;12M")
    press = MOUSE_RE.findall("\033[<32;88;36m")

    assert move == [("0", "44", "12", "M")]
    assert press == [("32", "88", "36", "m")]
