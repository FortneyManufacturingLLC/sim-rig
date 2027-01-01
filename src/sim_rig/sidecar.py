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
It parks to the left with its right face at X -372.5, 10 mm clear of the rig's
swept envelope at the default actuator mounts (rear fixed Y 40, front Y 1060,
spanX 752; left reach X -362.4 recalculated for the shifted RS mount at floor
Z -300), and its front kept flush with the current rig front at Y 1450 (frame
front Y 1450, rack/plexi to Y 1453).  The sidecar package's old -325.5 constant
was measured for the earlier centred mount; the wrapper uses -362.5 (0.09 mm
margin over the -362.41 sweep), which shifts the sidecar 34.5 mm further left
than the previous -328.0 setting.  Widening spanX or sliding frontY forward
moves the front actuators outward/forward and increases the swept reach, so the
10 mm clearance applies at default front actuator position.
"""
from __future__ import annotations

from dataclasses import replace

from ._sidecar import SIDECAR, SIDECAR_NODES, SidecarSpec, sidecar_instances_world

from .params import FLOOR_Z_MM

#: Recalculated swept left reach for the shifted RS mount (origin Y 550, floor -300,
#: pivot (290, 550, -100)) at default front actuator Y 1060: sidecar sweep gives
#: -362.41 mm; rounded up to -362.5 mm for margin.
SIDECAR_SWEPT_LEFT_X_MM: float = -362.5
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
