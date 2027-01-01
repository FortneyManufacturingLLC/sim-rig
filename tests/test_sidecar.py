# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the Sim-Rig-Sidecar placed beside the rig (floor Z -300)."""
from __future__ import annotations

import pytest

from sim_rig.params import FLOOR_Z_MM
from sim_rig.sidecar import SIDECAR_NODES, SIDECAR_SPEC, SIDECAR_SWEPT_LEFT_X_MM, sidecar_nodes


@pytest.fixture(scope="module")
def nodes():
    return sidecar_nodes()


def test_sidecar_floor_and_swept_clearance() -> None:
    assert FLOOR_Z_MM == -300.0
    spec = SIDECAR_SPEC
    assert spec.rig_floor_z_mm == FLOOR_Z_MM
    assert spec.rig_front_y_mm == 1450.0  # kept flush with the pulled-back rig front
    assert SIDECAR_SWEPT_LEFT_X_MM == -328.0  # recomputed sweep -327.82, rounded up
    assert spec.world_origin_mm == pytest.approx((-950.6, 68.24, -300.0))
    # right face X -338.0, swept rig left reach -328.0 -> 10 mm design clearance
    assert spec.world_right_face_x_mm == pytest.approx(-338.0)
    assert spec.rig_swept_left_x_mm == pytest.approx(-328.0)
    assert spec.rig_swept_left_x_mm - spec.world_right_face_x_mm == pytest.approx(10.0)
    # the original sidecar package placement was 2.5 mm closer to the rig
    assert spec.world_right_face_x_mm == pytest.approx(-335.5 - 2.5)


def test_sidecar_nodes_and_envelopes(nodes) -> None:
    assert set(nodes) == set(SIDECAR_NODES)
    counts = {name: len(parts) for name, parts in nodes.items()}
    assert counts == {
        "sidecar_frame": 14,
        "rack_plate": 2,
        "shelf_rails": 2,
        "sidecar_plexi": 3,
        "slide_rails": 2,
        "torrent_body": 21,
        "torrent_glass": 2,
    }
    all_boxes = []
    for parts in nodes.values():
        for part in parts:
            assert part.is_valid
            all_boxes.append(part.bounding_box())
    xs = [v for b in all_boxes for v in (b.min.X, b.max.X)]
    ys = [v for b in all_boxes for v in (b.min.Y, b.max.Y)]
    zs = [v for b in all_boxes for v in (b.min.Z, b.max.Z)]
    assert (min(xs), max(xs)) == pytest.approx((-953.6, -338.0), abs=0.1)
    assert (min(ys), max(ys)) == pytest.approx((65.065, 1453.0), abs=0.1)
    assert (min(zs), max(zs)) == pytest.approx((-300.0, 385.8), abs=0.1)
    # 24 in frame envelope (2.5 mm left of the package design, pulled 80 mm back
    # with the rig front so its front face stays flush at Y 1450)
    frame_boxes = [p.bounding_box() for p in nodes["sidecar_frame"]]
    fx = [v for b in frame_boxes for v in (b.min.X, b.max.X)]
    fy = [v for b in frame_boxes for v in (b.min.Y, b.max.Y)]
    fz = [v for b in frame_boxes for v in (b.min.Z, b.max.Z)]
    assert (min(fx), max(fx), min(fy), max(fy), min(fz), max(fz)) == pytest.approx(
        (-950.6, -341.0, 68.24, 1450.0, -300.0, 385.8), abs=0.1
    )
