
import math
import os
import select
import sys
import termios
import time
import tty

from sauron.eye.eye import generate_eye, set_eye_color
from sauron.utils.animations import clamp, smoothstep
from sauron.utils.config import (
    EYE_COLORS,
    FRAME_TIME,
    HEIGHT,
    MOUSE_RE,
    WIDTH,
    IRIS_INNER,
    IRIS_MID,
    IRIS_OUTER
)


def read_choice(fd):
    sys.stdout.write("\033[HSelect eye colour:\r\n")

    for key, (name, _, _) in EYE_COLORS.items():
        sys.stdout.write(f"{key}. {name}\r\n")

    sys.stdout.write("8. Custom RGB\r\nSelection: ")
    sys.stdout.flush()

    while True:
        choice = os.read(fd, 1).decode("latin1")
        if choice in EYE_COLORS or choice == "8":
            return choice


def read_rgb(fd):
    sys.stdout.write("\r\nEnter RGB values (R,G,B): ")
    sys.stdout.flush()

    tty.setcbreak(fd)
    values = ""

    while True:
        char = os.read(fd, 1).decode("latin1")
        if char in "\r\n":
            break
        values += char

    try:
        rgb = tuple(int(value.strip()) for value in values.split(","))
    except ValueError:
        raise ValueError("RGB values must be integers.") from None

    if len(rgb) != 3 or any(not 0 <= value <= 255 for value in rgb):
        raise ValueError(
            "RGB values must contain three integers between 0 and 255."
        )

    return rgb


def update_eye_color(rgb):
    IRIS_INNER = rgb
    IRIS_MID = tuple(int(channel * 0.7) for channel in rgb)
    IRIS_OUTER = tuple(int(channel * 0.4) for channel in rgb)


def main():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    target_x = target_y = 0.0
    current_x = current_y = 0.0

    start_time = time.perf_counter()

    blink_started = None
    blink_duration = 0.18

    try:
        tty.setraw(fd)

        sys.stdout.write("\033[?1003h\033[?1006h\033[?25l\033[2J")
        sys.stdout.flush()

        choice = read_choice(fd)

        if choice == "8":
            update_eye_color(read_rgb(fd))
        else:
            set_eye_color(choice)

        tty.setraw(fd)
        sys.stdout.write("\033[2J")

        while True:
            frame_start = time.perf_counter()

            while select.select([fd], [], [], 0)[0]:
                data = os.read(fd, 1024).decode("latin1")

                if "\x03" in data or "q" in data:
                    return

                for button, col, row, event in MOUSE_RE.findall(data):
                    button = int(button)
                    col = int(col)
                    row = int(row)

                    target_x = clamp(
                        col / WIDTH * 2.0 - 1.0,
                        -1.0,
                        1.0,
                    )

                    target_y = clamp(
                        row / HEIGHT * 2.0 - 1.0,
                        -1.0,
                        1.0,
                    )

                    if event == "M" and not button & 32 and not button & 64:
                        blink_started = frame_start

            current_x += (target_x - current_x) * 0.18
            current_y += (target_y - current_y) * 0.18

            elapsed_time = frame_start - start_time

            micro_x = math.sin(elapsed_time * 7.3) * 0.015
            micro_y = math.cos(elapsed_time * 5.9) * 0.015

            pupil_scale = 1.0 + 0.08 * math.sin(elapsed_time * 1.4)

            blink_cycle = elapsed_time % 4.6

            automatic_blink = (
                abs(math.cos((blink_cycle - 4.32) / 0.28 * math.pi))
                if blink_cycle > 4.32
                else 1.0
            )

            manual_blink = 1.0

            if blink_started is not None:
                progress = (
                    frame_start - blink_started
                ) / blink_duration

                if progress >= 1.0:
                    blink_started = None
                else:
                    manual_blink = smoothstep(
                        0.0,
                        1.0,
                        abs(progress * 2.0 - 1.0),
                    )

            blink = min(automatic_blink, manual_blink)

            frame = generate_eye(
                current_x + micro_x,
                current_y + micro_y,
                blink,
                pupil_scale,
            )

            sys.stdout.write(f"\033[H{frame}")
            sys.stdout.flush()

            frame_elapsed = time.perf_counter() - frame_start

            if frame_elapsed < FRAME_TIME:
                time.sleep(FRAME_TIME - frame_elapsed)

    finally:
        sys.stdout.write(
            "\033[?1003l"
            "\033[?1006l"
            "\033[?25h"
            "\033[0m"
            "\033[2J"
            "\033[H"
        )
        sys.stdout.flush()
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


if __name__ == "__main__":
    main()
