import pytest

import greg.main as main_module


def test_read_choice_accepts_configured_and_custom_choices(monkeypatch, capsys):
    responses = iter((b"q", b"8"))
    monkeypatch.setattr(main_module.os, "read", lambda fd, size: next(responses))

    assert main_module.read_choice(42) == "8"

    output = capsys.readouterr().out
    assert "Select eye colour" in output
    assert "8. Custom RGB" in output


@pytest.mark.parametrize(
    ("characters", "expected"),
    [
        (("2", "5", "5", ",", "1", "4", "0", ",", "4", "0", "\n"), (255, 140, 40)),
        (("0", ",", "0", ",", "0", "\r"), (0, 0, 0)),
    ],
)
def test_read_rgb_accepts_valid_input(monkeypatch, characters, expected):
    responses = iter(characters)
    monkeypatch.setattr(main_module.os, "read", lambda fd, size: next(responses).encode("latin1"))
    monkeypatch.setattr(main_module.tty, "setcbreak", lambda fd: None)

    assert main_module.read_rgb(42) == expected


@pytest.mark.parametrize(
    "characters",
    [
        ("a", ",", "1", ",", "2", "\n"),
        ("256", ",", "0", ",", "0", "\n"),
        ("1", ",", "2", "\n"),
    ],
)
def test_read_rgb_rejects_invalid_input(monkeypatch, characters):
    def read_characters(fd, size):
        for character in characters:
            yield character.encode("latin1")

    values = iter(read_characters(42, 1))
    monkeypatch.setattr(main_module.os, "read", lambda fd, size: next(values))
    monkeypatch.setattr(main_module.tty, "setcbreak", lambda fd: None)

    with pytest.raises(ValueError):
        main_module.read_rgb(42)
