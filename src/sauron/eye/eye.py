import math

from sauron.utils.animations import clamp, lerp_rgb, smoothstep
from sauron.utils.config import (
    CHAR_MAX,
    CHARS,
    EYE_COLORS,
    IRIS_INNER,
    IRIS_MID,
    IRIS_OUTER,
    NORMALISED_X,
    NORMALISED_Y,
)

skin_dark = (48, 32, 26)
skin_mid = (135, 92, 74)
skin_high = (210, 158, 132)

lash_color = (18, 12, 10)
sclera_shadow = (68, 72, 86)
sclera_bright = (248, 246, 242)
caruncle_color = (185, 95, 90)


def generate_eye(
    look_x=0.0,
    look_y=0.0,
    blink=1.0,
    pupil_scale=1.0,
    iris_inner=None,
    iris_mid=None,
    iris_outer=None,
):
    if iris_inner is None:
        iris_inner = IRIS_INNER
    if iris_mid is None:
        iris_mid = IRIS_MID
    if iris_outer is None:
        iris_outer = IRIS_OUTER

    lines = []

    upper_opening = clamp(blink * 0.62, 0.015, 0.70)
    lower_opening = clamp(blink * 0.54, 0.015, 0.60)

    gaze_x = look_x * 0.48
    gaze_y = look_y * 0.28

    pupil_radius = 0.19 * pupil_scale
    pupil_radius_squared = pupil_radius**2

    for y, normal_y in enumerate(NORMALISED_Y):
        row = []
        append = row.append
        previous_color = None

        for normal_x in NORMALISED_X:
            normalized_x = normal_x / 1.32
            eye_arch = max(0.0, 1.0 - normalized_x**2)

            lid_tilt = -0.04 * normal_x
            upper_lid = -upper_opening * eye_arch + lid_tilt
            lower_lid = lower_opening * eye_arch + lid_tilt

            if normal_y < upper_lid or normal_y > lower_lid or abs(normalized_x) > 1.0:
                if abs(normalized_x) <= 1.0:
                    lid_distance = (
                        upper_lid - normal_y
                        if normal_y < upper_lid
                        else normal_y - lower_lid
                    )
                else:
                    lid_distance = math.hypot(
                        abs(normal_x) - 1.32,
                        normal_y - lid_tilt,
                    )

                if (
                    normal_y < upper_lid
                    and abs(normalized_x) < 0.95
                    and lid_distance < 0.085
                    and math.sin(normal_x * 36.0 + normal_y * 18.0) > 0.15
                ):
                    color = lash_color
                    brightness = 0.85
                else:
                    crease_distance = abs(normal_y - upper_lid + 0.16 * eye_arch)

                    crease_shadow = (
                        1.0 - smoothstep(0.0, 0.055, crease_distance)
                        if normal_y < upper_lid and abs(normalized_x) < 0.92
                        else 0.0
                    )

                    orbital_shading = clamp(
                        1.0 - (normal_x**2 * 0.32 + normal_y**2 * 0.65)
                    )

                    brow_shadow = smoothstep(-0.25, -0.85, normal_y) * 0.55

                    cheek_highlight = (
                        smoothstep(0.25, 0.75, normal_y)
                        * (1.0 - abs(normalized_x) * 0.6)
                        * 0.35
                    )

                    lid_highlight = (1.0 - smoothstep(0.0, 0.09, lid_distance)) * 0.25

                    skin_tone = clamp(
                        orbital_shading * 0.75
                        - brow_shadow
                        - crease_shadow * 0.45
                        + cheek_highlight
                        + lid_highlight
                    )

                    if skin_tone < 0.5:
                        color = lerp_rgb(
                            skin_dark,
                            skin_mid,
                            skin_tone * 2.0,
                        )
                    else:
                        color = lerp_rgb(
                            skin_mid,
                            skin_high,
                            (skin_tone - 0.5) * 2.0,
                        )

                    brightness = clamp(0.12 + skin_tone * 0.78)

            else:
                pupil_x = normal_x - gaze_x
                pupil_y = normal_y - gaze_y
                distance_squared = pupil_x**2 + pupil_y**2

                upper_lid_shadow = 1.0 - smoothstep(0.0, 0.25, normal_y - upper_lid)

                lower_lid_ao = (
                    1.0 - smoothstep(0.0, 0.12, lower_lid - normal_y)
                ) * 0.38

                sphere_shading = clamp(pupil_x**2 * 0.38 + pupil_y**2 * 0.68)

                socket_depth = clamp(normal_x**2 * 0.18 + normal_y**2 * 0.28)

                sphere_shading = math.pow(
                    max(
                        0.0,
                        1.0 - clamp(sphere_shading * 0.78 + socket_depth * 0.22),
                    ),
                    0.75,
                )

                highlight_x = pupil_x + 0.13
                highlight_y = pupil_y + 0.11

                if highlight_x**2 + highlight_y**2 < 0.0055:
                    color = (255, 255, 255)
                    brightness = 0.99

                elif (pupil_x - 0.11) ** 2 + (pupil_y - 0.10) ** 2 < 0.0018:
                    color = (210, 225, 235)
                    brightness = 0.82

                elif distance_squared < pupil_radius_squared:
                    color = (8, 8, 10)
                    brightness = 0.06

                elif distance_squared < 0.2601:
                    iris_distance = math.sqrt(distance_squared)
                    iris_angle = math.atan2(pupil_y, pupil_x)

                    fibers = clamp(
                        0.5
                        + 0.32
                        * math.sin(
                            iris_angle * 28.0 + math.sin(iris_distance * 22.0) * 1.6
                        )
                        + 0.18 * math.sin(iris_angle * 64.0 - iris_distance * 18.0)
                    )

                    iris_position = clamp(
                        (iris_distance - pupil_radius) / (0.51 - pupil_radius)
                    )

                    if iris_position < 0.32:
                        color = lerp_rgb(
                            iris_inner,
                            iris_mid,
                            iris_position / 0.32,
                        )
                    else:
                        color = lerp_rgb(
                            iris_mid,
                            iris_outer,
                            smoothstep(0.32, 1.0, iris_position),
                        )

                    iris_shading = clamp(
                        (0.55 + 0.65 * fibers)
                        * (1.0 - upper_lid_shadow * 0.62)
                        * (1.0 - lower_lid_ao * 0.5)
                    )

                    color = tuple(int(channel * iris_shading) for channel in color)

                    brightness = clamp(0.22 + iris_shading * 0.72)

                else:
                    caruncle_blend = smoothstep(-0.98, -1.28, normal_x)

                    color = lerp_rgb(
                        sclera_bright,
                        caruncle_color,
                        caruncle_blend * 0.65,
                    )

                    vein_strength = smoothstep(0.55, 1.15, abs(normal_x))

                    vein_intensity = (
                        max(
                            0.0,
                            math.sin(normal_y * 42.0 + math.sin(normal_x * 14.0) * 2.5)
                            - 0.82,
                        )
                        * 5.5
                        * vein_strength
                    )

                    if vein_intensity > 0.0:
                        color = lerp_rgb(
                            color,
                            (185, 85, 85),
                            clamp(vein_intensity * 0.6),
                        )

                    perilimbal_glow = (
                        1.0
                        - smoothstep(
                            0.51,
                            0.78,
                            math.sqrt(distance_squared),
                        )
                    ) * 0.12

                    sclera_shading = clamp(
                        (sphere_shading + perilimbal_glow)
                        * (1.0 - upper_lid_shadow * 0.58)
                        * (1.0 - lower_lid_ao)
                    )

                    color = lerp_rgb(
                        sclera_shadow,
                        color,
                        sclera_shading,
                    )

                    brightness = clamp(0.18 + sclera_shading * 0.78)

            if color != previous_color:
                red, green, blue = color
                append(f"\033[38;2;{red};{green};{blue}m")
                previous_color = color

            append(CHARS[int(brightness * CHAR_MAX)])

        lines.append("".join(row))

    return "\033[0m\r\n".join(lines) + "\033[0m"


def set_eye_color(choice):
    global IRIS_INNER, IRIS_MID, IRIS_OUTER

    if choice not in EYE_COLORS:
        return IRIS_INNER, IRIS_MID, IRIS_OUTER

    _, inner, middle = EYE_COLORS[choice]
    outer = tuple(int(channel * 0.55) for channel in middle)

    IRIS_INNER = inner
    IRIS_MID = middle
    IRIS_OUTER = outer

    return IRIS_INNER, IRIS_MID, IRIS_OUTER


def set_eye_color_rgb(rgb):
    global IRIS_INNER, IRIS_MID, IRIS_OUTER

    IRIS_INNER = rgb
    IRIS_MID = tuple(int(channel * 0.7) for channel in rgb)
    IRIS_OUTER = tuple(int(channel * 0.4) for channel in rgb)

    return IRIS_INNER, IRIS_MID, IRIS_OUTER
