# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Superstructure carried over from the Pro Rig and Fortney's rebuild parts.

* :func:`build_wheel_mount_plate` - existing Pro Rig trapezoid wheel mount plate
  (approximate reference reconstruction, 580 x 160 x 4 mm, Ø110 bore)
* :func:`build_wheel_mount_bracket` - one of the two approximate side brackets
  that tie the wheel mount plate to the existing uprights

The existing and new uprights, the new second-level 40120 side beams and the new
front crossmember are plain profile extrusions built by :mod:`sim_rig.profiles`
and placed by :mod:`sim_rig.model`.
"""
from __future__ import annotations

import math

from build123d import (
    Box,
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    extrude,
)

from .params import WHEEL_MOUNT, WheelMountParams


def build_wheel_mount_plate(params: WheelMountParams = WHEEL_MOUNT) -> Part:
    """Existing Pro Rig wheel mount plate (local XY = face, +Z = thickness).

    Trapezoid plate measured from the Micro Center dimension drawing and photo:
    580 mm bottom width, 212 mm flat top, 160 mm tall, 89 mm straight shoulders,
    O110 mm centre bore with four radial slots, horizontal slots, angled side
    cutouts and centre parting slots.  Origin at the centre of the bottom edge;
    the plate spans X +/- width/2 and Y 0..height.  Approximate reference, not
    for fabrication.
    """
    w2, h, t2 = params.width_mm / 2.0, params.height_mm, params.top_width_mm / 2.0
    sh = params.shoulder_height_mm
    cy = h * 0.50
    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            Polygon(
                (-w2, 0),
                (w2, 0),
                (w2, sh),
                (t2, h),
                (-t2, h),
                (-w2, sh),
                align=None,
            )
        extrude(amount=params.thickness_mm)
        # centre bore
        with Locations((0, cy, 0)):
            Cylinder(
                radius=params.center_bore_mm / 2.0,
                height=params.thickness_mm * 2.0,
                mode=Mode.SUBTRACT,
            )
        # four radial slots around the bore
        for ang in (45.0, 135.0, 225.0, 315.0):
            r = params.center_bore_mm / 2.0 + 17.0
            x = r * math.cos(math.radians(ang))
            y = cy + r * math.sin(math.radians(ang))
            with Locations((x, y, params.thickness_mm / 2.0)):
                Box(
                    34.0,
                    12.0,
                    params.thickness_mm * 2.0,
                    rotation=(0, 0, ang),
                    mode=Mode.SUBTRACT,
                )
        # four horizontal slots each side + two angled side cutouts
        for sx in (-1.0, 1.0):
            for dy in (-45.0, -15.0, 15.0, 45.0):
                with Locations((sx * 115.0, cy + dy, params.thickness_mm / 2.0)):
                    Box(46.0, 9.0, params.thickness_mm * 2.0, mode=Mode.SUBTRACT)
            with Locations((sx * 188.0, cy, params.thickness_mm / 2.0)):
                Box(
                    90.0,
                    56.0,
                    params.thickness_mm * 2.0,
                    rotation=(0, 0, sx * 22.0),
                    mode=Mode.SUBTRACT,
                )
        # side mounting flanges (behind the plate, +Z local) with two bolt holes each
        for sx in (-1.0, 1.0):
            fx = sx * (w2 - 1.0 - params.thickness_mm / 2.0)
            with Locations((fx, 46.0, -30.0)):
                Box(params.thickness_mm, 70.0, 80.0)
            for yy in (30.0, 62.0):
                with Locations((fx, yy, -30.0)):
                    Cylinder(
                        radius=5.0,
                        height=params.thickness_mm * 3.0,
                        rotation=(0, 90, 0),
                        mode=Mode.SUBTRACT,
                    )
    return bp.part


def build_wheel_mount_bracket(params: WheelMountParams = WHEEL_MOUNT) -> Part:
    """Approximate side bracket box, local origin at its centre."""
    w, d, h = params.bracket_size_mm
    return Box(w, d, h)


__all__ = ["build_wheel_mount_bracket", "build_wheel_mount_plate"]
