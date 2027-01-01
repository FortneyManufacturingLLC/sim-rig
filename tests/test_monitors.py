# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the three-monitor array layout on the sim-rig monitor stand."""
from __future__ import annotations

import math

import pytest

from lg_27gp83b import SPEC
from sim_rig.model import monitor_array_layout
from sim_rig.params import VARIANTS


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _add(origin, vec, scale=1.0):
    return tuple(origin[i] + vec[i] * scale for i in range(3))


def test_monitor_array_parameters() -> None:
    arr = VARIANTS["standard"].monitors
    assert arr.mount_gap_mm == pytest.approx(2.0 * 25.4)  # 2 in = 50.8 mm
    assert arr.spacer_mm == 10.0
    assert arr.side_yaw_deg == 45.0
    assert (arr.monitor_width_mm, arr.monitor_height_mm, arr.monitor_depth_mm) == (
        pytest.approx((614.2, 364.8, 51.7))
    )
    # vendored monitor reference model still has the v3 flat-back envelope
    env = SPEC
    assert (env.width_mm, env.height_mm, env.depth_mm) == (614.2, 364.8, 51.7)
    assert env.vesa_hole_centers == ((-50.0, -50.0), (50.0, -50.0), (-50.0, 50.0), (50.0, 50.0))


def test_vesa_plate_mount_gap_and_monitor_spacer() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    mon = params.monitor_stand
    arr = params.monitors
    plate_half = mon.plate_thickness_mm / 2.0
    depth = arr.monitor_depth_mm

    # centre plate rear face is 50.8 mm ahead of the beam's driver face (Y=1040)
    centre = layout.placements["centre"]
    assert centre.normal == pytest.approx((0.0, -1.0))
    assert layout.beam_front_y_mm - (centre.plate_center[1] + plate_half) == pytest.approx(50.8)
    for name in ("centre", "left", "right"):
        p = layout.placements[name]
        n = (p.normal[0], p.normal[1], 0.0)
        # monitor back plane (local z = depth) sits 10 mm in front of plate face
        back = _add(p.monitor_origin, p.monitor_frame[2], depth)
        signed = _dot(
            tuple(back[i] - p.plate_center[i] for i in range(3)), n
        ) - plate_half
        assert signed == pytest.approx(arr.spacer_mm, abs=1e-6)
        # monitor centre plane height matches plate centre (Z=1060)
        assert p.monitor_origin[2] == pytest.approx(layout.z_mid_mm)


def test_side_monitors_at_45_deg_and_front_inner_corners_just_touch() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    arr = params.monitors
    centre = layout.placements["centre"]
    left = layout.placements["left"]
    right = layout.placements["right"]
    w = arr.monitor_width_mm

    # yaw between centre and each side normal is exactly 45 degrees
    for side in (left, right):
        cosang = centre.normal[0] * side.normal[0] + centre.normal[1] * side.normal[1]
        assert math.degrees(math.acos(max(-1.0, min(1.0, cosang)))) == pytest.approx(45.0)
        assert side.monitor_origin[2] == pytest.approx(centre.monitor_origin[2])

    # centre monitor front-left / front-right corners (local z=0 front plane)
    c_origin = centre.monitor_origin
    c_frame = centre.monitor_frame
    c_front_left = _add(c_origin, c_frame[0], +w / 2.0)  # local +X maps to world -X
    c_front_right = _add(c_origin, c_frame[0], -w / 2.0)

    # side monitor front inner corner: local X=-w/2 for left, +w/2 for right
    l_front_inner = _add(left.monitor_origin, left.monitor_frame[0], -w / 2.0)
    r_front_inner = _add(right.monitor_origin, right.monitor_frame[0], +w / 2.0)
    assert l_front_inner == pytest.approx(c_front_left, abs=1e-6)
    assert r_front_inner == pytest.approx(c_front_right, abs=1e-6)


def test_monitors_line_up_with_wheel_plate_and_clear_shared_uprights() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    arr = params.monitors
    w = arr.monitor_width_mm
    d = arr.monitor_depth_mm
    # centre monitor spans Y 643.5..695.2 -> sits right in the wheel-plate Y band
    # (wheel mount plate spans Y 670..750) and well ahead of shared uprights Y 800..880
    c = layout.placements["centre"]
    y_front = c.monitor_origin[1]
    y_back = y_front + d
    assert (y_front, y_back) == pytest.approx((643.5, 695.2), abs=1e-6)
    assert y_back < 800.0
    for name in ("left", "right"):
        p = layout.placements[name]
        ys = [
            p.monitor_origin[1]
            + p.monitor_frame[0][1] * sx * w / 2.0
            + p.monitor_frame[2][1] * sz
            for sx in (-1.0, 1.0)
            for sz in (0.0, d)
        ]
        assert max(ys) < 800.0  # every monitor stays in front of the shared uprights
    # the monitor beam is on the driver-facing face of the shared uprights
    assert layout.beam_front_y_mm == pytest.approx(760.0)


def test_arm_and_clamp_plate_solution() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    mon = params.monitor_stand
    # side plates sit along their arm directions from the shifted pivots
    for side_name, side in (("left", -1.0), ("right", 1.0)):
        px, py = layout.side_pivots[side_name]
        a = math.radians(layout.side_yaw_deg)
        dx, dy = side * math.sin(a), -math.cos(a)
        n = layout.placements[side_name].normal
        plate = layout.placements[side_name].plate_center
        expected = (
            px + dx * layout.side_arm_t_mm + n[0] * (22.0 + layout.mount_gap_mm),
            py + dy * layout.side_arm_t_mm + n[1] * (22.0 + layout.mount_gap_mm),
        )
        assert (plate[0], plate[1]) == pytest.approx(expected, abs=1e-6)
        # 95 mm of arm behind the pivot + 151.5 mm to plate centre stays within 580 mm arm
        assert mon.pivot_from_arm_end_mm + layout.side_arm_t_mm < mon.arm_length_mm
    # symmetry about the rig centreline X=290
    assert layout.side_pivots["left"][0] + layout.side_pivots["right"][0] == pytest.approx(580.0)
    assert layout.placements["left"].plate_center[0] + layout.placements["right"].plate_center[0] == pytest.approx(580.0)
