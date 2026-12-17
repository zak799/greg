
import math
import os
import re
import select
import shutil
import sys
import termios
import time
import tty

MOUSE_RE = re.compile(rb"\x1b\[<(\d+);(\d+);(\d+)M")

FRAME_RATE = 60
FRAME_TIME = 1 / FRAME_RATE

SPACING_X = 2
SPACING_Y = 1

RADIUS = 35.0
STRENGTH = 1.0
SMOOTHING = 14.0

BASE_ANGLE = -math.pi / 4
GLYPHS = ("/", "\\")

def main():
    fd = sys.stdin.fileno()
    out = sys.stdout.fileno()
    old_settings = termios.tcgetattr(fd)

    read = os.read
    write = os.write

    width, height = shutil.get_terminal_size()

    target_x = width / 2
    target_y = height / 2

    columns = max(1, width // SPACING_X)
    rows = max(1, height // SPACING_Y)

    angles = [BASE_ANGLE] * (columns * rows)

    input_buffer = bytearray()
    previous_frame = None

    running = False

    try:
        tty.setraw(fd)
        running = True

        write(
            out,
            b"\033[?1049h"
            b"\033[?25l"
            b"\033[2J"
            b"\033[?1003h"
            b"\033[?1006h"
        )

        previous_time = time.perf_counter()
        next_frame = previous_time
        next_resize = previous_time

        while True:
            now = time.perf_counter()
            dt = min(now - previous_time, 0.05)
            previous_time = now

            ready, _, _ = select.select(
                [fd], [], [],
                max(0.0, next_frame - now)
            )

            if ready:
                data = read(fd, 4096)

                if not data or b"\x03" in data or b"q" in data or b"Q" in data:
                    break

                input_buffer.extend(data)

                last_match = None

                for match in MOUSE_RE.finditer(input_buffer):
                    _, mx, my = map(int, match.groups())
                    target_x = mx - 1
                    target_y = my - 1
                    last_match = match

                if last_match:
                    del input_buffer[:last_match.end()]
                elif len(input_buffer) > 64:
                    del input_buffer[:-32]

            if now >= next_resize:
                new_width, new_height = shutil.get_terminal_size()

                if (new_width, new_height) != (width, height):
                    width, height = new_width, new_height
                    columns = max(1, width // SPACING_X)
                    rows = max(1, height // SPACING_Y)
                    angles = [BASE_ANGLE] * (columns * rows)
                    previous_frame = None

                next_resize = now + 0.25

            target_x = max(0, min(target_x, width - 1))
            target_y = max(0, min(target_y, height - 1))

            alpha = -math.expm1(-SMOOTHING * dt)

            frame = bytearray()
            frame.extend(b"\033[H")

            for row in range(rows):
                cy = row * SPACING_Y

                for col in range(columns):
                    cx = col * SPACING_X

                    dx = target_x - cx
                    dy = (target_y - cy) * 2.0

                    distance = math.hypot(dx, dy)

                    if distance < RADIUS and distance > 0.01:
                        influence = 1.0 - distance / RADIUS
                        influence = influence * influence * STRENGTH

                        target_angle = math.atan2(dy, dx)

                        diff = (
                            target_angle - BASE_ANGLE + math.pi
                        ) % (2 * math.pi) - math.pi

                        desired = BASE_ANGLE + diff * influence
                    else:
                        desired = BASE_ANGLE

                    index = row * columns + col
                    current = angles[index]

                    delta = (
                        desired - current + math.pi
                    ) % (2 * math.pi) - math.pi

                    current += delta * alpha
                    angles[index] = current

                    glyph = "/" if math.sin(current) < 0 else "\\"

                    frame.extend(glyph.encode())

                    if SPACING_X > 1:
                        frame.extend(b" " * (SPACING_X - 1))

                if row < rows - 1:
                    frame.extend(b"\033[E")

            rendered = bytes(frame)

            if rendered != previous_frame:
                write(out, rendered)
                previous_frame = rendered

            next_frame += FRAME_TIME

            if next_frame < time.perf_counter():
                next_frame = time.perf_counter()

    except KeyboardInterrupt:
        pass

    finally:
        if running:
            write(
                out,
                b"\033[?1003l"
                b"\033[?1006l"
                b"\033[?25h"
                b"\033[?1049l"
            )
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


if __name__ == "__main__":
    main()
