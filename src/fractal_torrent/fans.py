# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Reference geometry for the Torrent's axial case fans.

Fans are parametric blockouts: a square rounded frame with the mounting holes
and impeller bore, a hub, pitched blades and four rear struts. Local frame:
the fan is centred on the origin in XY, the inflow face sits at ``z = 0`` and
the exhaust face at ``z = thickness`` (air flows along local +Z).

Mounting-hole spacing follows Fractal Design's Torrent fan tables (125 mm for
140 mm fans, 165 mm for 180 mm fans; the common 105 mm for 120 mm fans).
"""
from __future__ import annotations

from build123d import (
    Align,
    Box,
    Circle,
    Compound,
    Cylinder,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
)

FAN_HOLE_SPACING_MM: dict[float, float] = {120.0: 105.0, 140.0: 125.0, 180.0: 165.0}
FAN_HUB_DIAMETER_MM: dict[float, float] = {120.0: 44.0, 140.0: 50.0, 180.0: 64.0}
FAN_BLADE_COUNT: dict[float, int] = {120.0: 7, 140.0: 7, 180.0: 7}
FAN_MOUNT_SCREW_DIAMETER_MM = 4.5


def fan_hole_spacing_mm(size_mm: float) -> float:
    """Centre-to-centre spacing of the four mounting holes."""
    return FAN_HOLE_SPACING_MM.get(float(size_mm), 0.89 * float(size_mm))


def build_axial_fan(
    size_mm: float = 140.0,
    thickness_mm: float = 25.0,
    *,
    blade_count: int | None = None,
    hub_diameter_mm: float | None = None,
) -> Compound:
    """Build one axial fan blockout (Compound) in its local frame."""
    size = float(size_mm)
    t = float(thickness_mm)
    blades_n = int(blade_count or FAN_BLADE_COUNT.get(size, 7))
    bore = 0.90 * size
    hub_d = float(hub_diameter_mm or FAN_HUB_DIAMETER_MM.get(size, 0.36 * size))
    spacing = fan_hole_spacing_mm(size)

    # Frame ring: rounded square with the impeller bore and 4 mounting holes.
    frame = extrude(RectangleRounded(size, size, 0.07 * size) - Circle(bore / 2.0), t)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            frame -= Pos(sx * spacing / 2.0, sy * spacing / 2.0, t / 2.0) * Cylinder(
                FAN_MOUNT_SCREW_DIAMETER_MM / 2.0, t + 2.0
            )

    # Hub, set back slightly from both faces.
    hub_h = 0.78 * t
    hub = Pos(0.0, 0.0, 0.11 * t) * Cylinder(
        hub_d / 2.0, hub_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

    # Pitched blades between hub and frame.
    r_in, r_out = hub_d / 2.0, bore / 2.0
    blade_len = (r_out - r_in) + 0.6
    blade_chord = 0.24 * size
    blade_t = max(1.2, 0.045 * t)
    r_mid = (r_in + r_out) / 2.0
    blades = []
    for i in range(blades_n):
        pitch = Rot(32.0, 0.0, 0.0) * Box(blade_len, blade_chord, blade_t)
        blades.append(Rot(0.0, 0.0, 360.0 * i / blades_n) * Pos(r_mid, 0.0, t / 2.0) * pitch)

    # Four straight struts on the exhaust side.
    struts = []
    strut_t = max(1.5, 0.06 * t)
    for i in range(4):
        strut = Box(r_out - r_in + 1.0, 4.5, strut_t)
        struts.append(
            Rot(0.0, 0.0, 45.0 + 90.0 * i) * Pos(r_mid, 0.0, 0.80 * t) * strut
        )

    return Compound(
        children=[frame, hub, *blades, *struts],
        label=f"fan-{size:g}x{t:g}",
    )


__all__ = ["build_axial_fan", "fan_hole_spacing_mm"]
