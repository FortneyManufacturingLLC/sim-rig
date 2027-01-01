# SPDX-License-Identifier: GPL-3.0-only
"""Viewer placement of the RSL Speedwoofer 10S MKII beside the motion platform.

The subwoofer geometry comes from the vendored first-party ``rsl_10s_mkii``
reference package (sibling repo ``../rsl-speedwoofer-10s-mkii`` @ ``ca50469``).
It is viewer-only geometry, positioned on the same floor plane as the RS
ULTIMATE platform underside, just to the left of the platform's left edge and
flush with the platform's front edge, with its driver aimed diagonally back
toward the seat (45 deg from +X toward -Y).
"""
from __future__ import annotations

import math

from build123d import Part

from rsl_10s_mkii import SPEC, build_instances

from .model import _placed
from .params import RigParams, SubwooferParams


def subwoofer_parts(params: RigParams) -> list[Part]:
    """World-placed RSL Speedwoofer 10S MKII bodies for the viewer."""
    sub: SubwooferParams = params.subwoofer
    a = math.radians(sub.yaw_deg)
    # Driver normal d = (cos a, -sin a): inward (+X) and back toward seat (-Y).
    # Local frame: +X -> (sin a, cos a), +Y (rear/port) -> (-cos a, sin a), +Z up.
    ex = (math.sin(a), math.cos(a), 0.0)
    ey = (-math.cos(a), math.sin(a), 0.0)
    ez = (0.0, 0.0, 1.0)
    bodies = [
        inst.body
        for inst in build_instances(SPEC, include_grille=sub.include_grille)
    ]
    trial = [_placed(b, (0.0, 0.0, sub.floor_z_mm), ex, ey, ez) for b in bodies]
    boxes = [b.bounding_box() for b in trial]
    max_x = max(b.max.X for b in boxes)
    max_y = max(b.max.Y for b in boxes)
    origin = (
        (sub.platform_left_x_mm - sub.side_gap_mm) - max_x,
        sub.platform_front_y_mm - max_y,
        sub.floor_z_mm,
    )
    return [_placed(b, origin, ex, ey, ez) for b in bodies]


__all__ = ["subwoofer_parts"]
