"""Draw the entropy line, the blog's visual: a wave that speeds up until it collapses into a mess.

Run `python3 images/entropy-line.py` to write entropy-line.svg next to this file.
entropy-line.png is for link previews: the same drawing at 82% on the site's background (#fbfbf9),
with a slightly thicker line and wide margins, because WhatsApp crops the sides.
"""
from math import atan2, cos, exp, degrees, pi, radians, sin
from pathlib import Path

middle = 322
calm_height, final_height = 78, 262
wave_length = 345
calm_turns, messy_turns = 2.6, 17.85
steps_per_turn = 240


def smooth(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def shake(step):
    """Slow, small wandering, like a real hand."""
    return (1.6 * sin(step / 23) + 1.1 * sin(step / 9.7 + 1), 1.9 * sin(step / 19 + 2) + 1.0 * sin(step / 8.3))


def line():
    drift, points = 114, []
    for step in range(-10, 0):  # a calm horizontal line first
        points.append((drift + step, middle))
    for step in range(int((calm_turns + messy_turns) * steps_per_turn) + 1):
        turn = step / steps_per_turn
        phase = 2 * pi * turn
        since = turn - calm_turns
        disorder = smooth(since / 3)
        growth = min(1, max(0, since / messy_turns)) ** 1.25
        height = calm_height + (final_height - calm_height) * growth
        height *= 1 - 0.62 * smooth((since - messy_turns + 1.3) / 1.1)  # the end curls back inside
        drift += (wave_length * exp(-turn / 1.7) + 14) / steps_per_turn  # every wave is narrower than the last
        size = 0.64 + 0.17 * sin(0.41 * phase + 0.5)
        lean = 0.8 * sin(0.23 * phase)
        loop_x = 0.72 * height * (size + 0.1) * cos(phase + lean) + 0.2 * height * sin(0.31 * phase)
        loop_y = size * sin(phase) + (1 - size) * sin(0.43 * phase + 1)
        shape = (1 - disorder) * smooth(turn / 0.36) * sin(phase) + disorder * loop_y
        shake_x, shake_y = shake(step)
        points.append((drift + disorder * (loop_x + shake_x), middle - height * shape + shake_y * disorder))
    return points


def origin(first):
    """An almost perfect circle; the line leaves from its right side."""
    loop = []
    for step in range(141):
        progress = step / 140
        angle = radians(-364 * (1 - progress))
        radius = 8.5 + 0.3 * sin(2 * angle)
        loop.append((radius * cos(angle), -radius * sin(angle)))
    shift_x, shift_y = first[0] - loop[-1][0], first[1] - loop[-1][1]
    return [(x + shift_x, y + shift_y) for x, y in loop]


def heading(points, index):
    (x, y), (next_x, next_y) = points[index - 6], points[index]
    return atan2(y - next_y, next_x - x)


points = line()
stops = [index for index in range(len(points) - 300, len(points)) if 15 < degrees(heading(points, index)) < 40]
points = points[: (stops[-1] if stops else len(points) - 1) + 1]
tip, direction = points[-1], heading(points, len(points) - 1)
head = []
for turn, length, bend in ((152, 27, 3), (-147, 23, -2)):
    angle = direction + radians(turn)
    end_x, end_y = tip[0] + length * cos(angle), tip[1] - length * sin(angle)
    bend_x = (tip[0] + end_x) / 2 + bend * sin(angle)
    bend_y = (tip[1] + end_y) / 2 + bend * cos(angle)
    head.append(f"M{end_x:.1f},{end_y:.1f} Q{bend_x:.1f},{bend_y:.1f} {tip[0]:.1f},{tip[1]:.1f}")
points = origin(points[0]) + points
path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
drawing = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" fill="none" stroke="#1c1c1b" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<path d="{path}"/>
<path d="{' '.join(head)}"/>
</svg>
"""
Path(__file__).with_suffix(".svg").write_text(drawing)
