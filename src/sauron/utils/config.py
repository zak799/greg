import re


CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
CHAR_MAX = len(CHARS) - 1

WIDTH = 88
HEIGHT = 36

TARGET_FPS = 60.0
FRAME_TIME = 1.0 / TARGET_FPS

ASPECT_RATIO = 2.0

NORMALISED_X = [
    ((x / (WIDTH - 1)) * 2.0 - 1.0) * (WIDTH / (HEIGHT * ASPECT_RATIO))
    for x in range(WIDTH)
]

NORMALISED_Y = [(y / (HEIGHT - 1)) * 2.0 - 1.0 for y in range(HEIGHT)]

MOUSE_RE = re.compile(r"\033\[<(\d+);(\d+);(\d+)([Mm])")

IRIS_INNER = (195, 138, 62)
IRIS_MID = (48, 128, 118)
IRIS_OUTER = (22, 58, 62)

EYE_COLORS = {
    "1": ("Blue", (105, 145, 195), (35, 90, 155)),
    "2": ("Green", (130, 175, 100), (45, 105, 65)),
    "3": ("Brown", (190, 130, 65), (95, 55, 25)),
    "4": ("Hazel", (185, 155, 75), (65, 105, 65)),
    "5": ("Grey", (170, 180, 190), (75, 90, 110)),
    "6": ("Purple", (160, 110, 190), (75, 40, 110)),
    "7": ("Red", (185, 85, 85), (100, 25, 35)),
}
