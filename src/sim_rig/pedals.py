# SPDX-License-Identifier: GPL-3.0-only
"""Placement of the DIY Sim Racing FFB Pedal V3I triple pedal unit (viewer-only).

The geometry is the V3I fork's three-pedal assembly (CC BY-NC-SA 4.0), baked
into ``models/ffb-pedal-v3i.glb`` in its own model frame (X along the overhead
extrusions / rearward, Y up, Z lateral) with a root-node matrix that places it
in the sim-rig frame.  It is not part of the rig's CAD assembly/BOM/STEP.

Placement chosen here (all millimetres, sim-rig frame):
* centred on the rig centreline X = 290;
* the front of the hanging foot pads is flush with the shifted bottom pedal
  deck's front edge at Y = 1370, so the pads sit over the front half of the
  deck and the overhead frame/servos extend back over the deck/seat footwell;
* the lowest point of the pedal pads is 100 mm above the deck top (deck top
  Z = 170 -> pad bottoms at Z = 270).
"""
from __future__ import annotations

#: V3I model-space bounding box (x0, x1, y0, y1, z0, z1) from the pedal repo.
V3I_MODEL_BOUNDS_MM: tuple[float, float, float, float, float, float] = (
    -208.2696,
    529.0284,
    -157.09,
    73.3353,
    -175.4,
    175.4031,
)

#: Viewer layer ids / GLB node names in the baked pedal GLB.
V3I_NODE_NAMES: tuple[str, ...] = (
    "frame_and_rail",
    "static_hardware",
    "screw_L",
    "screw_C",
    "screw_R",
    "pedal_L",
    "pedal_C",
    "pedal_R",
    "linkage_L",
    "linkage_C",
    "linkage_R",
    "carriage_L",
    "carriage_C",
    "carriage_R",
)

#: Rig-frame placement targets.
PEDAL_DECK_TOP_Z_MM: float = 170.0
V3I_FOOT_ABOVE_DECK_MM: float = 100.0
V3I_FOOT_BOTTOM_Z_MM: float = PEDAL_DECK_TOP_Z_MM + V3I_FOOT_ABOVE_DECK_MM  # 270
V3I_FRONT_Y_MM: float = 1370.0  # front edge of the shifted bottom pedal deck
V3I_CENTER_X_MM: float = 290.0

#: Pedal model origin (X=0, Y=0, Z=0) in the sim-rig frame.
V3I_ORIGIN_X_MM: float = V3I_CENTER_X_MM
V3I_ORIGIN_Y_MM: float = V3I_FRONT_Y_MM + V3I_MODEL_BOUNDS_MM[0]  # 1161.7304
V3I_ORIGIN_Z_MM: float = V3I_FOOT_BOTTOM_Z_MM - V3I_MODEL_BOUNDS_MM[2]  # 427.09

#: Expected world-frame bounding box of the placed V3I assembly.
V3I_WORLD_BOUNDS_MM: tuple[float, float, float, float, float, float] = (
    V3I_ORIGIN_X_MM - V3I_MODEL_BOUNDS_MM[5],  # 114.5969
    V3I_ORIGIN_X_MM - V3I_MODEL_BOUNDS_MM[4],  # 465.4
    V3I_ORIGIN_Y_MM - V3I_MODEL_BOUNDS_MM[1],  # 632.7020
    V3I_ORIGIN_Y_MM - V3I_MODEL_BOUNDS_MM[0],  # 1370.0
    V3I_ORIGIN_Z_MM + V3I_MODEL_BOUNDS_MM[2],  # 270.0
    V3I_ORIGIN_Z_MM + V3I_MODEL_BOUNDS_MM[3],  # 500.4253
)


def v3i_model_to_rig(point_mm: tuple[float, float, float]) -> tuple[float, float, float]:
    """Map one V3I model-frame point (mm) into the sim-rig frame (mm)."""
    x, y, z = point_mm
    return (
        V3I_ORIGIN_X_MM - z,
        V3I_ORIGIN_Y_MM - x,
        V3I_ORIGIN_Z_MM + y,
    )


def v3i_root_gltf_matrix() -> list[float]:
    """Column-major glTF (metres) root matrix mapping the V3I GLB into the rig frame.

    The pedal GLB's child geometry uses glTF = (X_m, Y_m, Z_m)/1000 (model axes
    with Y up); the sim-rig glTF frame is (X_rig, Z_rig, -Y_rig)/1000.  The
    combined map is gx = 0.290 - z, gy = z0/1000 + y, gz = -y0/1000 + x.
    """
    return [
        0.0, 0.0, 1.0, 0.0,       # column 0: child +x -> gz
        0.0, 1.0, 0.0, 0.0,       # column 1: child +y -> gy
        -1.0, 0.0, 0.0, 0.0,      # column 2: child +z -> -gx
        V3I_ORIGIN_X_MM / 1000.0,
        V3I_ORIGIN_Z_MM / 1000.0,
        -V3I_ORIGIN_Y_MM / 1000.0,
        1.0,
    ]


__all__ = [
    "PEDAL_DECK_TOP_Z_MM",
    "V3I_CENTER_X_MM",
    "V3I_FOOT_ABOVE_DECK_MM",
    "V3I_FOOT_BOTTOM_Z_MM",
    "V3I_FRONT_Y_MM",
    "V3I_MODEL_BOUNDS_MM",
    "V3I_NODE_NAMES",
    "V3I_ORIGIN_X_MM",
    "V3I_ORIGIN_Y_MM",
    "V3I_ORIGIN_Z_MM",
    "V3I_WORLD_BOUNDS_MM",
    "v3i_model_to_rig",
    "v3i_root_gltf_matrix",
]
