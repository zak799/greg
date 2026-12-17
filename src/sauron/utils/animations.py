def clamp(value, minimum=0.0, maximum=1.0):
    return max(minimum, min(maximum, value))


def smoothstep(edge_start, edge_end, value):
    t = clamp((value - edge_start) / (edge_end - edge_start))
    return t * t * (3.0 - 2.0 * t)


def lerp_rgb(color_start, color_end, amount):
    amount = clamp(amount)

    return tuple(
        int(start + (end - start) * amount)
        for start, end in zip(color_start, color_end)
    )
