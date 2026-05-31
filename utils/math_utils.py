"""Math utilities for game calculations."""

import math


def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    dx = x2 - x1
    dy = y2 - y1
    return math.sqrt(dx * dx + dy * dy)


def distance_sq(x1: float, y1: float, x2: float, y2: float) -> float:
    dx = x2 - x1
    dy = y2 - y1
    return dx * dx + dy * dy


def angle_to(x1: float, y1: float, x2: float, y2: float) -> float:
    return math.atan2(y2 - y1, x2 - x1)


def normalize(x: float, y: float) -> tuple[float, float]:
    length = math.sqrt(x * x + y * y)
    if length < 1e-8:
        return 0.0, 0.0
    return x / length, y / length


def clamp(value: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(max_val, value))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def circle_collision(x1, y1, r1, x2, y2, r2) -> bool:
    dx = x2 - x1
    dy = y2 - y1
    dist_sq = dx * dx + dy * dy
    radii = r1 + r2
    return dist_sq <= radii * radii


def point_in_rect(px, py, rx, ry, rw, rh) -> bool:
    return rx <= px <= rx + rw and ry <= py <= ry + rh


def deg_to_rad(degrees: float) -> float:
    return degrees * math.pi / 180.0


def rad_to_deg(radians: float) -> float:
    return radians * 180.0 / math.pi
