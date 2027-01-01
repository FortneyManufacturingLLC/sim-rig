# SPDX-License-Identifier: GPL-3.0-only
"""Placement of the DIY Sim Racing FFB Pedal V3I triple pedal unit (viewer-only).

The geometry is the V3I fork's three-pedal assembly (CC BY-NC-SA 4.0), baked
into ``models/ffb-pedal-v3i.glb`` in its own model frame (X along the overhead
extrusions, Y up, Z lateral) with a root-node matrix that places it in the
sim-rig frame.  It is not part of the rig's CAD assembly/BOM/STEP.

Model orientation (``ffb_pedal``): the foot-pad face normal points toward
**-X** and slightly up; the overhead frame / servos run toward **+X**.  In the
sim-rig frame the driver sits at low Y and the pedals are in front of them at
high Y, so the correct (non-mirrored) placement maps:

* model +X -> rig +Y (overhead frame extends forward, foot pads are on the
  driver side of the frame)
* model +Y -> rig +Z (up)
* model +Z -> rig +X (lateral; proper rotation, left/right labels preserved)

Placement chosen here (all millimetres, sim-rig frame):
* centred on the rig centreline X = 290;
* the hanging foot-pad layer is centred over the shifted floor pedal deck in
  Y (deck Y 1010..1370, centre Y 1190) so the pads sit Y 1111.2..1268.8 above
  the deck; the overhead frame extends forward to Y 1848.4, passing 22.5 mm
  above the front uprights / upper front crossmember (frame bottom Z 382.5 >
  top Z 360);
* the lowest point of the foot pads is 100 mm above the deck top (deck top
  Z = 170 -> pad bottoms at Z = 270; overhead frame top Z 500.4).
"""
from __future__ import annotations

#: V3I model-space bounding box (x0, x1, y0, y1, z0, z1) at source commit 4f250a1d.
V3I_MODEL_BOUNDS_MM: tuple[float, float, float, float, float, float] = (
    -208.2040,
    529.0284,
    -157.09,
    73.3353,
    -175.4,
    175.4031,
)

#: Model-space bounds of the three hanging pedal layers (arms + foot pads).
V3I_PEDAL_LAYER_X_BOUNDS_MM: tuple[float, float] = (-208.2040, -50.6100)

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
PEDAL_DECK_REAR_Y_MM: float = 1010.0
PEDAL_DECK_FRONT_Y_MM: float = 1370.0
PEDAL_DECK_CENTER_Y_MM: float = (PEDAL_DECK_REAR_Y_MM + PEDAL_DECK_FRONT_Y_MM) / 2.0  # 1190
V3I_FOOT_ABOVE_DECK_MM: float = 100.0
V3I_FOOT_BOTTOM_Z_MM: float = PEDAL_DECK_TOP_Z_MM + V3I_FOOT_ABOVE_DECK_MM  # 270
V3I_CENTER_X_MM: float = 290.0

#: Pedal model origin (X=0, Y=0, Z=0) in the sim-rig frame.
V3I_ORIGIN_X_MM: float = V3I_CENTER_X_MM
_pedal_center_x = (
    V3I_PEDAL_LAYER_X_BOUNDS_MM[0] + V3I_PEDAL_LAYER_X_BOUNDS_MM[1]
) / 2.0  # -129.407
V3I_ORIGIN_Y_MM: float = PEDAL_DECK_CENTER_Y_MM - _pedal_center_x  # 1319.407
V3I_ORIGIN_Z_MM: float = V3I_FOOT_BOTTOM_Z_MM - V3I_MODEL_BOUNDS_MM[2]  # 427.09

#: World Y range of the hanging pedal-layer footprint (centred over the deck).
V3I_WORLD_PAD_Y_BOUNDS_MM: tuple[float, float] = (
    V3I_ORIGIN_Y_MM + V3I_PEDAL_LAYER_X_BOUNDS_MM[0],
    V3I_ORIGIN_Y_MM + V3I_PEDAL_LAYER_X_BOUNDS_MM[1],
)

#: Expected world-frame bounding box of the placed V3I assembly.
V3I_WORLD_BOUNDS_MM: tuple[float, float, float, float, float, float] = (
    V3I_ORIGIN_X_MM + V3I_MODEL_BOUNDS_MM[4],  # 114.5969
    V3I_ORIGIN_X_MM + V3I_MODEL_BOUNDS_MM[5],  # 465.4031
    V3I_ORIGIN_Y_MM + V3I_MODEL_BOUNDS_MM[0],  # 1111.1370
    V3I_ORIGIN_Y_MM + V3I_MODEL_BOUNDS_MM[1],  # 1848.4351
    V3I_ORIGIN_Z_MM + V3I_MODEL_BOUNDS_MM[2],  # 270.0
    V3I_ORIGIN_Z_MM + V3I_MODEL_BOUNDS_MM[3],  # 500.4253
)


def v3i_model_to_rig(point_mm: tuple[float, float, float]) -> tuple[float, float, float]:
    """Map one V3I model-frame point (mm) into the sim-rig frame (mm).

    Proper rotation: model (X, Y, Z) -> rig (X = 290 + Z, Y = origin_y + X,
    Z = origin_z + Y).  The pads' -X face normal therefore points to -Y
    (toward the driver) and up.
    """
    x, y, z = point_mm
    return (
        V3I_ORIGIN_X_MM + z,
        V3I_ORIGIN_Y_MM + x,
        V3I_ORIGIN_Z_MM + y,
    )


def v3i_pad_normal_rig() -> tuple[float, float, float]:
    """Foot-pad face normal in the rig frame (points toward the driver, slightly up)."""
    # V3I rest pad-local +X -> V3 floor frame (-0.970, 0.243), inverted and
    # rotated to the rest pose -> model (-0.891, +0.452, 0) in X-Y.
    model_normal = (-0.891007, 0.453990, 0.0)
    x, y, z = model_normal
    return (z, x, y)


def v3i_root_gltf_matrix() -> list[float]:
    """Column-major glTF (metres) root matrix mapping the V3I GLB into the rig frame.

    The pedal GLB's child geometry uses glTF = (X_m, Y_m, Z_m)/1000 (model axes
    with Y up); the sim-rig glTF frame is (X_rig, Z_rig, -Y_rig)/1000.  The
    combined map is gx = 0.290 + z, gy = z0/1000 + y, gz = -y0/1000 - x.
    """
    return [
        0.0, 0.0, -1.0, 0.0,      # column 0: child +x -> -gz
        0.0, 1.0, 0.0, 0.0,       # column 1: child +y -> gy
        1.0, 0.0, 0.0, 0.0,       # column 2: child +z -> +gx
        V3I_ORIGIN_X_MM / 1000.0,
        V3I_ORIGIN_Z_MM / 1000.0,
        -V3I_ORIGIN_Y_MM / 1000.0,
        1.0,
    ]


__all__ = [
    "PEDAL_DECK_CENTER_Y_MM",
    "PEDAL_DECK_FRONT_Y_MM",
    "PEDAL_DECK_REAR_Y_MM",
    "PEDAL_DECK_TOP_Z_MM",
    "V3I_CENTER_X_MM",
    "V3I_FOOT_ABOVE_DECK_MM",
    "V3I_FOOT_BOTTOM_Z_MM",
    "V3I_MODEL_BOUNDS_MM",
    "V3I_NODE_NAMES",
    "V3I_ORIGIN_X_MM",
    "V3I_ORIGIN_Y_MM",
    "V3I_ORIGIN_Z_MM",
    "V3I_PEDAL_LAYER_X_BOUNDS_MM",
    "V3I_WORLD_BOUNDS_MM",
    "V3I_WORLD_PAD_Y_BOUNDS_MM",
    "v3i_model_to_rig",
    "v3i_pad_normal_rig",
    "v3i_root_gltf_matrix",
]
