# SPDX-License-Identifier: GPL-3.0-only
"""Viewer placement of the Sim-Rig-Sidecar beside the rig.

Geometry comes from the vendored first-party sidecar package
(``sim_rig._sidecar``) and ``fractal_torrent`` packages (sibling repos
``../sim-rig-sidecar`` @ ``1d6396b`` and ``../fractal-torrent`` @ ``39f40fe``).
The sidecar is vendored under the ``sim_rig`` namespace rather than as a
top-level ``sim_rig_sidecar`` package so installing ``sim-rig`` does not
shadow the real ``sim-rig-sidecar`` package in environments that depend on
both.  The sidecar stands on the same room
floor as the current RS ULTIMATE platform underside (rig Z = -300): its local
world floor default (-220) is overridden with :data:`sim_rig.params.FLOOR_Z_MM`.
It parks to the left with its right face at X -338.0, 10 mm clear of the rig's
swept envelope at the default 752 x 1020 mm actuator spacing (left reach
X -327.9 recalculated for the current RS mount at floor Z -300), and its front
kept flush with the current rig front at Y 1450 (frame front Y 1450, rack/plexi
to Y 1453): the 80 mm floor-deck/front-upright pullback moves the sidecar back
80 mm with it.  The sidecar package's old -325.5 constant was measured for the
earlier -220 mount with the rig 80 mm lower relative to the pivot; the wrapper
raises that constant to -328.0 (0.2 mm margin over the -327.82 sweep).
Widening spanX beyond default moves the left actuators outward, so the 10 mm
clearance applies at default spacing.
"""
from __future__ import annotations

from dataclasses import replace

from ._sidecar import SIDECAR, SIDECAR_NODES, SidecarSpec, sidecar_instances_world

from .params import FLOOR_Z_MM

#: Recalculated swept left reach for the current RS mount (floor -300, pivot Z -100):
#: sidecar sweep gives -327.82 mm; rounded up to -328.0 mm for margin.
SIDECAR_SWEPT_LEFT_X_MM: float = -328.0
#: Current rig front Y (front uprights Y 1370..1450 after the deck pullback).
SIDECAR_RIG_FRONT_Y_MM: float = 1450.0
#: Sidecar specification placed in the sim-rig viewer.
SIDECAR_SPEC: SidecarSpec = replace(
    SIDECAR,
    rig_floor_z_mm=FLOOR_Z_MM,
    rig_swept_left_x_mm=SIDECAR_SWEPT_LEFT_X_MM,
    rig_front_y_mm=SIDECAR_RIG_FRONT_Y_MM,
)


def sidecar_nodes() -> dict[str, list]:
    """Viewer node name -> world-placed sidecar / Torrent bodies."""
    out: dict[str, list] = {node: [] for node in SIDECAR_NODES}
    for inst in sidecar_instances_world(SIDECAR_SPEC):
        out[inst.group].append(inst.body)
    return out


__all__ = [
    "SIDECAR_NODES",
    "SIDECAR_RIG_FRONT_Y_MM",
    "SIDECAR_SPEC",
    "SIDECAR_SWEPT_LEFT_X_MM",
    "sidecar_nodes",
]
