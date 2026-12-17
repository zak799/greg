![Greg](src/assets/greg.png "Greg")


Greg is a terminal-rendered eye animation. It draws a 88 x 36 ANSI true-color
image, follows the mouse cursor, and simulates pupil movement and blinking.


## Demo


![Greg](src/assets/image.png "Greg")

[<iframe src="https://streamable.com/e/vjcl53" width="100%" height="100%" frameborder="0" allowfullscreen style="width:100%;height:100%;position:absolute;left:0px;top:0px;overflow:hidden;"></iframe>
](https://github.com/zak799/greg/blob/a2365145ae4eca632882c3bafc697ab94543adc6/src/assets/main.mp4)


## Requirements

- Python 3.12 or newer
- A terminal with ANSI 24-bit color and mouse tracking support
- Linux/Unix-like system with `termios` support
- `uv` for the recommended setup

## Install

Clone the repository and install the project and dependencies:

```bash
git clone <repository-url>
cd greg
uv sync
```

## Run

Start the terminal animation with:

```bash
uv run greg
```

On startup, greg asks you to select an eye color:

| Key | Color |
| --- | --- |
| 1 | Blue |
| 2 | Green |
| 3 | Brown |
| 4 | Hazel |
| 5 | Grey |
| 6 | Purple |
| 7 | Red |
| 8 | Custom RGB |

For a custom color, enter three comma-separated integers from `0` to `255`, for
example:

```text
255,140,40
```

## Controls

- **Move the mouse:** look toward the cursor.
- **Click:** trigger a manual blink.
- **`q` or `Ctrl+C`:** exit and restore the terminal.

The eye also blinks automatically at intervals.

## How it works

The application uses terminal escape sequences for raw input, screen rendering,
cursor control, true-color output, and mouse reporting.

1. `greg.main:main` enables the terminal's raw mode and mouse tracking.
2. It collects a color choice and reads mouse events as ANSI escape sequences.
3. Target gaze coordinates are smoothed toward the current cursor position.
4. `generate_eye()` builds the frame one character at a time.
5. Each frame includes:
   - skin and eyelid shading
   - sclera shading and vein detail
   - iris fibers and depth
   - pupil and highlights
   - automatic and manual blink states
   - small periodic motion that gives the pupil a natural micro-movement
6. Frames are rendered at approximately 60 FPS and terminal settings are restored
   on exit.

## Project structure

```text
src/greg/
  __init__.py       Installed package entry point
  main.py           Terminal input loop and rendering loop
  eye/eye.py        Eye frame generator and iris colors
  utils/animations.py
                    Clamp, smoothstep, and RGB interpolation helpers
  utils/config.py   Canvas size, timing, input regex, and palette
```

## Development

Run directly from the source tree:

```bash
uv run greg
```

Format and lint Python sources with the configured Ruff dependency:

```bash
uv run ruff check .
uv run ruff format --check .
```

## License

MIT. See [LICENSE](LICENSE).
