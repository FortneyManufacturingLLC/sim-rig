# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Seat-area hardware ported from ``tk-racing-pro`` (commit ``03fd3ae``).

Viewer-only accessory geometry that rides with the rig: two 4040 x 500 seat
rails with three corner brackets each, a forward-sticking U pull handle, and
the two telescoping seat sliders linked by one V-shaped front release bar.
All coordinates are in the sim-rig world frame (X across, +Y toward the
pedals/front, +Z up).
"""
from __future__ import annotations

import itertools
import math

from build123d import Box, Compound, Cylinder, Location, Part, Sphere

from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location

from .profiles import profile_4040


def _placed(shape, origin, ex, ey, ez):
    """Return ``shape`` placed in the rigid frame (origin, ex, ey, ez)."""
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def _rod(points, radius: float) -> list[Part]:
    """Cylinder segments with ball joints along a polyline (bent tube / handle)."""
    parts: list[Part] = []
    for p0, p1 in itertools.pairwise(points):
        d = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        length = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        ez = (d[0] / length, d[1] / length, d[2] / length)
        ref = (0.0, 1.0, 0.0) if abs(ez[1]) < 0.9 else (1.0, 0.0, 0.0)
        ex = (
            ref[1] * ez[2] - ref[2] * ez[1],
            ref[2] * ez[0] - ref[0] * ez[2],
            ref[0] * ez[1] - ref[1] * ez[0],
        )
        n = math.sqrt(ex[0] * ex[0] + ex[1] * ex[1] + ex[2] * ex[2])
        ex = (ex[0] / n, ex[1] / n, ex[2] / n)
        ey = (
            ez[1] * ex[2] - ez[2] * ex[1],
            ez[2] * ex[0] - ez[0] * ex[2],
            ez[0] * ex[1] - ez[1] * ex[0],
        )
        parts.append(_placed(Cylinder(radius=radius, height=length), mid, ex, ey, ez))
        parts.append(Sphere(radius=radius).translate(p0))
        parts.append(Sphere(radius=radius).translate(p1))
    return parts


def _seat_pull_handle_parts() -> list[Part]:
    """Pivot blocks + 12 mm forward-sticking U pull handle at the rails' front end.

    Side and front elevations of the Pro Rig drawing: the handle is not an
    upright arch.  It leaves the rails' inner faces at Y ~ 434, Z ~ 204 and
    sticks 116 mm forward (toward the pedals, +Y) as a horizontal U - arms
    along +Y to Y ~ 530, chamfered corners, and a crossbar at Y = 544 spanning
    the opening (X 82..498), with the pivot blocks on the rail inner faces at
    Y 412..452.
    """
    parts: list[Part] = []
    for px in (93.0, 487.0):
        parts.append(Box(26.0, 40.0, 36.0).translate((px, 432.0, 202.0)))
    parts.extend(
        _rod(
            [
                (82.0, 434.0, 204.0),
                (82.0, 530.0, 204.0),
                (94.0, 544.0, 204.0),
                (486.0, 544.0, 204.0),
                (498.0, 530.0, 204.0),
                (498.0, 434.0, 204.0),
            ],
            6.0,
        )
    )
    return parts


def build_seat_pull_handle() -> Compound:
    """Seat pull handle: forward-sticking 12 mm U handle on two pivot blocks."""
    return Compound(children=_seat_pull_handle_parts(), label="seat-pull-handle")


def build_seat_rails(length_mm: float = 500.0, include_handle: bool = True) -> Compound:
    """Pro Rig / Elite seat bracket rails + corner brackets (+ optional handle).

    Two 4040 x 500 seat rails on the base crossmembers at Z 120..160, X 40..80
    and 500..540, Y 0..500, with three silver 90-degree brackets per rail
    (rear crossmember and both sides of the middle crossmember).
    """
    parts: list[Part] = []
    for side, x0 in ((-1.0, 40.0), (1.0, 500.0)):
        parts.append(
            _placed(
                profile_4040(length_mm),
                (x0, length_mm, 120.0),
                (1, 0, 0), (0, 0, 1), (0, -1, 0),
            )
        )
        bx = 38.0 if side < 0 else 542.0  # vertical leg against the seat rail
        hx = 23.0 if side < 0 else 557.0  # horizontal leg on the base rail top
        for y in (62.0, 436.0, 504.0):
            parts.append(Box(4.0, 30.0, 26.0).translate((bx, y, 133.0)))
            parts.append(Box(34.0, 30.0, 4.0).translate((hx, y, 122.0)))
    if include_handle:
        parts.extend(_seat_pull_handle_parts())
    return Compound(children=parts, label="seat-rails")


def build_seat_sliders() -> Compound:
    """TK Racing seat slider pair with the V-shaped front release bar.

    Two telescoping black steel tracks on the 4040 seat rails: 44 x 370 lower
    channels (Z 160..172) and 34 x 330 upper slides (Z 172..182); one slim
    V-shaped release bar links both sliders' front ends at track level.
    """
    parts: list[Part] = []
    for xc in (60.0, 520.0):
        parts.append(Box(44.0, 370.0, 12.0).translate((xc, 250.0, 166.0)))
        parts.append(Box(34.0, 330.0, 10.0).translate((xc, 245.0, 177.0)))
    parts.extend(
        _rod(
            [
                (82.0, 416.0, 168.0),
                (290.0, 472.0, 164.0),
                (498.0, 416.0, 168.0),
            ],
            4.5,
        )
    )
    return Compound(children=parts, label="seat-sliders")


__all__ = [
    "build_seat_pull_handle",
    "build_seat_rails",
    "build_seat_sliders",
]
