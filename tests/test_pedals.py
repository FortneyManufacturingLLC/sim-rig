# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the V3I three-pedal GLB and its placement above the floor pedal deck."""
from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np
import pytest

from sim_rig.params import VARIANTS
from sim_rig.pedals import (
    PEDAL_DECK_TOP_Z_MM,
    V3I_FOOT_ABOVE_DECK_MM,
    V3I_FOOT_BOTTOM_Z_MM,
    V3I_FRONT_Y_MM,
    V3I_NODE_NAMES,
    V3I_WORLD_BOUNDS_MM,
    v3i_model_to_rig,
    v3i_root_gltf_matrix,
)

ROOT = Path(__file__).resolve().parents[1]
PEDAL_GLB = ROOT / "models" / "ffb-pedal-v3i.glb"


def _doc():
    blob = PEDAL_GLB.read_bytes()
    assert blob[:4] == b"glTF"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    return json.loads(blob[20 : 20 + chunk_length])


def _world_bounds_mm(doc):
    root = next(n for n in doc["nodes"] if n.get("name") == "ffb_pedal_v3i")
    matrix = np.array(root["matrix"], dtype=float).reshape(4, 4).T
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            accessor = doc["accessors"][prim["attributes"]["POSITION"]]
            for x in (accessor["min"][0], accessor["max"][0]):
                for y in (accessor["min"][1], accessor["max"][1]):
                    for z in (accessor["min"][2], accessor["max"][2]):
                        p = matrix @ np.array([x, y, z, 1.0])
                        for i in range(3):
                            mins[i] = min(mins[i], p[i])
                            maxs[i] = max(maxs[i], p[i])
    # glTF rig coords (X, Z_up, -Y_front) metres -> rig (X, Y, Z) mm
    return (
        mins[0] * 1000.0,
        maxs[0] * 1000.0,
        -maxs[2] * 1000.0,
        -mins[2] * 1000.0,
        mins[1] * 1000.0,
        maxs[1] * 1000.0,
    )


def test_v3i_glb_nodes_and_root_matrix() -> None:
    assert PEDAL_GLB.is_file() and PEDAL_GLB.stat().st_size > 5_000_000
    doc = _doc()
    mesh_nodes = {n.get("name") for n in doc["nodes"] if "mesh" in n}
    assert mesh_nodes == set(V3I_NODE_NAMES)
    root = next(n for n in doc["nodes"] if n.get("name") == "ffb_pedal_v3i")
    assert root["matrix"] == pytest.approx(v3i_root_gltf_matrix(), abs=1e-12)


def test_v3i_world_placement_on_floor_pedal_deck() -> None:
    doc = _doc()
    bounds = _world_bounds_mm(doc)
    assert bounds == pytest.approx(V3I_WORLD_BOUNDS_MM, abs=0.15)
    x0, x1, y0, y1, z0, z1 = bounds
    params = VARIANTS["standard"]
    deck = params.deck_y0_mm  # floor pedal deck rear edge; front is +360
    deck_front = deck + params.deck_depth_mm
    assert deck == 1010.0 and deck_front == 1370.0
    # centred on the rig centreline X=290
    assert (x0 + x1) / 2.0 == pytest.approx(290.0, abs=0.1)
    # front of the hanging foot pads flush with the shifted deck front edge
    assert y1 == pytest.approx(V3I_FRONT_Y_MM, abs=0.15)
    assert y1 == pytest.approx(deck_front, abs=0.15)
    # lowest point of the pedals 100 mm above the deck top surface
    assert V3I_FOOT_BOTTOM_Z_MM == PEDAL_DECK_TOP_Z_MM + V3I_FOOT_ABOVE_DECK_MM
    assert z0 == pytest.approx(270.0, abs=0.15)
    assert z0 - params.deck_shoulder_height_mm - 10.0 == pytest.approx(100.0, abs=0.15)
    # whole unit stays above the deck top and inside the deck/base width
    assert z0 > 170.0
    assert x0 > -10.0 and x1 < 590.0
    assert z1 == pytest.approx(500.425, abs=0.2)


def test_v3i_model_frame_mapping() -> None:
    # model frame: +X rearward, +Y up, +Z lateral; rig: -Y is rearward, +Z up
    assert v3i_model_to_rig((0.0, 0.0, 0.0)) == pytest.approx((290.0, 1161.7304, 427.09))
    assert v3i_model_to_rig((100.0, 50.0, -10.0)) == pytest.approx(
        (290.0 + 10.0, 1161.7304 - 100.0, 427.09 + 50.0)
    )
