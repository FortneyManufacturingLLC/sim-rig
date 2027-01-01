# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Superstructure carried over from the Pro Rig and Fortney's rebuild parts.

* :func:`build_wheel_mount_plate` - existing Pro Rig trapezoid wheel mount plate
  (approximate reference reconstruction, 580 x 160 x 4 mm, Ø110 bore)
* :func:`build_wheel_mount_bracket` - one of the two approximate side brackets
  that tie the wheel mount plate to the existing uprights
* :func:`build_vesa_plate` - 220 x 220 x 4 mm VESA 100/200 monitor plate with
  concave side scallops (from the donor triple monitor stand)
* :func:`build_monitor_clamp_plate` - tapered plan-traced clamp plates (left /
  right mirror pair) from the reference monitor stand v0.4.5
* :func:`build_monitor_bracket_h` / :func:`build_monitor_bracket_v` /
  :func:`build_monitor_clamp_bolt` / :func:`build_monitor_pivot_bolt` - clamp
  corner bracket legs, bolt heads and arm pivot bolts

The existing and new uprights, the upper 40120 side beams, the monitor crossbar
and arms are plain profile extrusions built by :mod:`sim_rig.profiles` and
placed by :mod:`sim_rig.model`.
"""
from __future__ import annotations

import math

from build123d import (
    Box,
    BuildPart,
    BuildSketch,
    Circle,
    Cylinder,
    Locations,
    Mode,
    Part,
    Plane,
    Polygon,
    RectangleRounded,
    extrude,
    fillet,
)

from .params import MONITOR_STAND, WHEEL_MOUNT, MonitorStandParams, WheelMountParams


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


def build_vesa_plate(params: MonitorStandParams = MONITOR_STAND) -> Part:
    """Donor 220 x 220 x 4 mm VESA 100/200 monitor plate, local XY centred.

    Traced from the product photos: rounded corners, a concave radius-55 scallop
    centred on each side (80 mm wide, 18 mm deep), 100 x 100 and 200 x 200 VESA
    hole squares, and perimeter holes flanking the scallops.  Thickness is
    centred on local Z like the reference model.
    """
    size_mm = params.plate_size_mm
    vesa_mm = params.vesa_inner_mm
    vesa_outer_mm = params.vesa_outer_mm
    thickness_mm = params.plate_thickness_mm
    half = size_mm / 2.0
    scallop_r = 55.0
    scallop_off = half + 37.0  # chord 80 mm, sagitta 18 mm
    with BuildPart() as bp:
        with BuildSketch(Plane.XY):
            RectangleRounded(size_mm, size_mm, 10.0)
            for sx, sy in ((0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)):
                with Locations((sx * scallop_off, sy * scallop_off)):
                    Circle(scallop_r, mode=Mode.SUBTRACT)
        extrude(amount=thickness_mm)
        # VESA 200 and 100 hole squares
        for sq, dia in ((vesa_outer_mm, 7.0), (vesa_mm, 8.5)):
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    with Locations((sx * sq / 2.0, sy * sq / 2.0, thickness_mm / 2.0)):
                        Cylinder(radius=dia / 2.0, height=thickness_mm * 3.0, mode=Mode.SUBTRACT)
        # extra perimeter holes flanking the scallops (as on the product plates)
        for hx, hy in (
            (32.0, 84.0), (-32.0, 84.0), (32.0, -84.0), (-32.0, -84.0),
            (84.0, 32.0), (84.0, -32.0), (-84.0, 32.0), (-84.0, -32.0),
        ):
            with Locations((hx, hy, thickness_mm / 2.0)):
                Cylinder(radius=3.25, height=thickness_mm * 3.0, mode=Mode.SUBTRACT)
    return bp.part.translate((0.0, 0.0, -thickness_mm / 2.0))


def build_monitor_clamp_plate(
    params: MonitorStandParams = MONITOR_STAND, side: float = -1.0
) -> Part:
    """Tapered monitor clamp plate (tk-racing-pro v0.4.5 plan-traced outline).

    Local XY is relative to the beam centre X and the beam's driver-face Y:
    a 150 mm wide flag flat against the beam face tapering back to the arm
    pivot corner 130 mm behind the beam and 30 mm outboard of the beam end,
    with the inner shoulder 35 mm behind the beam.  side = -1 is the left/top
    plate, side = +1 the right/bottom plate (mirrored about X=0).
    """
    pts = [
        (side * 700.0, 0.0),
        (side * 550.0, 0.0),
        (side * 552.0, -35.0),
        (side * 730.0, -130.0),
    ]
    pivot = pts[3]
    shoulder = pts[2]
    with BuildPart() as bp:
        with BuildSketch(Plane.XY) as sk:
            Polygon(*pts, align=None)
            pick = [
                v
                for v in sk.vertices()
                if (abs(v.X - pivot[0]) < 1.0 and abs(v.Y - pivot[1]) < 1.0)
                or (abs(v.X - shoulder[0]) < 1.0 and abs(v.Y - shoulder[1]) < 1.0)
            ]
            fillet(pick, radius=10.0)
        extrude(amount=params.clamp_plate_thickness_mm)
    return bp.part


def build_monitor_bracket_h(params: MonitorStandParams = MONITOR_STAND) -> Part:
    """Horizontal leg of a monitor clamp corner bracket, centred locally."""
    return Box(26.0, 24.0, 4.0)


def build_monitor_bracket_v(params: MonitorStandParams = MONITOR_STAND) -> Part:
    """Vertical leg of a monitor clamp corner bracket, centred locally."""
    return Box(26.0, 4.0, 24.0)


def build_monitor_clamp_bolt(params: MonitorStandParams = MONITOR_STAND) -> Part:
    """Bolt head/stud on a clamp corner bracket (centred locally along Z)."""
    return Cylinder(radius=4.5, height=8.0)


def build_monitor_pivot_bolt(params: MonitorStandParams = MONITOR_STAND) -> Part:
    """Vertical arm pivot bolt, centred locally along Z."""
    return Cylinder(radius=6.0, height=params.crossbar_height_mm + 16.0)


__all__ = [
    "build_monitor_bracket_h",
    "build_monitor_bracket_v",
    "build_monitor_clamp_bolt",
    "build_monitor_clamp_plate",
    "build_monitor_pivot_bolt",
    "build_vesa_plate",
    "build_wheel_mount_bracket",
    "build_wheel_mount_plate",
]
