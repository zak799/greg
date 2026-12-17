import pytest

from greg.utils.animations import clamp, lerp_rgb, smoothstep


@pytest.mark.parametrize(
    ("value", "minimum", "maximum", "expected"),
    [
        (-2.0, -1.0, 1.0, -1.0),
        (0.25, -1.0, 1.0, 0.25),
        (2.0, -1.0, 1.0, 1.0),
        (-5.0, 0.0, 1.0, 0.0),
    ],
)
def test_clamp(value, minimum, maximum, expected):
    assert clamp(value, minimum, maximum) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0.0, 0.0),
        (0.25, 0.15625),
        (0.5, 0.5),
        (0.75, 0.84375),
        (1.0, 1.0),
    ],
)
def test_smoothstep(value, expected):
    assert smoothstep(0.0, 1.0, value) == pytest.approx(expected)


def test_smoothstep_maps_outside_values_to_edges():
    assert smoothstep(0.0, 1.0, -1.0) == 0.0
    assert smoothstep(0.0, 1.0, 2.0) == 1.0


def test_lerp_rgb_returns_integers_and_clamps_amount():
    assert lerp_rgb((0, 100, 200), (100, 200, 250), 0.5) == (50, 150, 225)
    assert lerp_rgb((0, 0, 0), (255, 255, 255), -1.0) == (0, 0, 0)
    assert lerp_rgb((0, 0, 0), (255, 255, 255), 2.0) == (255, 255, 255)
