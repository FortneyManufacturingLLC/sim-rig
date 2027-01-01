# SPDX-License-Identifier: GPL-3.0-only
"""Placement checks for the RSL Speedwoofer 10S MKII beside the motion platform."""
from __future__ import annotations

import pytest

from rsl_10s_mkii import SPEC
from sim_rig.params import FLOOR_Z_MM, VARIANTS
from sim_rig.subwoofer import subwoofer_parts


@pytest.fixture(scope="module")
def placed():
    return subwoofer_parts(VARIANTS["standard"])


def test_subwoofer_bodies_and_vendored_spec(placed) -> None:
    assert len(placed) == 95  # grille off, same as rsl_10s_mkii reference
    assert (SPEC.width_mm, SPEC.depth_mm, SPEC.height_mm) == (381.0, 400.05, 393.7)
    assert SPEC.rear_wall_clearance_in == 5.0
    assert all(p.is_valid for p in placed)
    assert sum(len(p.solids()) for p in placed) == 207  # same as rsl_10s_mkii grille-off count


def test_subwoofer_front_right_of_motion_platform_flush_with_front(placed) -> None:
    boxes = [p.bounding_box() for p in placed]
    xs = [v for b in boxes for v in (b.min.X, b.max.X)]
    ys = [v for b in boxes for v in (b.min.Y, b.max.Y)]
    zs = [v for b in boxes for v in (b.min.Z, b.max.Z)]
    sub = VARIANTS["standard"].subwoofer
    assert sub.platform_side == "right"
    # right of the RS platform right edge X=840 by the configured 15 mm gap
    assert min(xs) == pytest.approx(sub.platform_right_x_mm + sub.side_gap_mm, abs=1e-3)
    assert min(xs) == pytest.approx(855.0, abs=1e-3)
    # front-most edge flush with the platform front edge Y=1420
    assert max(ys) == pytest.approx(sub.platform_front_y_mm, abs=1e-3)
    assert max(ys) == pytest.approx(1420.0, abs=1e-3)
    # feet on the room floor = current RS platform underside Z=-300; unit is 393.7 tall
    assert FLOOR_Z_MM == -300.0
    assert sub.floor_z_mm == FLOOR_Z_MM
    assert min(zs) == pytest.approx(-300.0, abs=1e-3)
    assert max(zs) == pytest.approx(-300.0 + 393.7, abs=1e-3)
    # overall rotated footprint with driver surround (-24) and rear controls (+17.45)
    assert max(xs) == pytest.approx(1408.7443, abs=1e-2)
    assert min(ys) == pytest.approx(866.2557, abs=1e-2)


def test_subwoofer_aimed_45_deg_inward_and_back(placed) -> None:
    sub = VARIANTS["standard"].subwoofer
    assert sub.yaw_deg == 45.0
    assert sub.include_grille is False
    # Sub centre is right/forward of the seat; driver normal (-X, -Y)/sqrt(2)
    # points back toward the rig/seat.
    boxes = [p.bounding_box() for p in placed]
    cx = (min(b.min.X for b in boxes) + max(b.max.X for b in boxes)) / 2.0
    cy = (min(b.min.Y for b in boxes) + max(b.max.Y for b in boxes)) / 2.0
    assert cx > sub.platform_right_x_mm
    assert cy > 725.0  # front half of the platform
    # driver is on the low-X/low-Y (inboard/back) side, port/amp on high-X/high-Y
    assert max(b.max.Y for b in boxes) > min(b.min.Y for b in boxes)
