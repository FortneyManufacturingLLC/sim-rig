# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the three-monitor array layout on the sim-rig monitor stand."""
from __future__ import annotations

import math

import pytest

from lg_27gp83b import SPEC
from lg_27gp83b.body import build_head_instances as build_monitor_instances
from sim_rig.model import (
    _placed,
    monitor_array_layout,
    monitor_convergence_point,
    top_monitor_placement,
    wheel_mount_top_z_mm,
)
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
    assert arr.top_monitor_gap_mm == 0.0  # top monitor bottom edge flush with centre top
    assert arr.top_monitor_upside_down is True  # thick chin/bezel at the top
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

    # centre plate rear face is 50.8 mm ahead of the beam's driver face (Y=880)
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


def test_monitors_moved_back_120_to_uprights_and_dropped_to_wheel_mount_top() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    arr = params.monitors
    w = arr.monitor_width_mm
    d = arr.monitor_depth_mm
    # Head moved back 120 mm: centre monitor now Y 763.5..815.2 (was 643.5..695.2)
    c = layout.placements["centre"]
    y_front = c.monitor_origin[1]
    y_back = y_front + d
    assert (y_front, y_back) == pytest.approx((763.5, 815.2), abs=1e-6)
    for name in ("left", "right"):
        p = layout.placements[name]
        ys = [
            p.monitor_origin[1]
            + p.monitor_frame[0][1] * sx * w / 2.0
            + p.monitor_frame[2][1] * sz
            for sx in (-1.0, 1.0)
            for sz in (0.0, d)
        ]
        assert max(ys) == pytest.approx(800.0574, abs=0.02)  # side monitor bodies
    # the beam is back on the REAR face of the shared uprights (Y 880..920)
    assert layout.beam_front_y_mm == pytest.approx(880.0)
    # every lower monitor's physical bottom edge equals the tilted wheel-mount top
    wheel_top = wheel_mount_top_z_mm(params)
    assert wheel_top == pytest.approx(739.1319, abs=0.01)
    for name in ("centre", "left", "right"):
        assert layout.placements[name].monitor_origin[2] - arr.monitor_height_mm / 2.0 == pytest.approx(
            wheel_top, abs=1e-6
        )
    assert layout.z_mid_mm == pytest.approx(921.5319, abs=0.01)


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


def test_lower_monitor_normals_converge_at_driver_head_point() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    conv = monitor_convergence_point(params)
    # The 45 deg side monitors' screen-centre normals meet the centre normal
    # 741.4 mm ahead of the centre screen plane at the shifted centre height.
    assert conv == pytest.approx((290.0, 22.095015, 921.531917), abs=1e-5)
    for name in ("centre", "left", "right"):
        place = layout.placements[name]
        n = (place.normal[0], place.normal[1], 0.0)
        t = _dot(tuple(conv[i] - place.monitor_origin[i] for i in range(3)), n)
        assert t > 0.0
        hit = _add(place.monitor_origin, n, t)
        assert hit == pytest.approx(conv, abs=1e-6)


def test_fourth_monitor_upside_down_flush_above_centre_and_pitched_at_convergence() -> None:
    params = VARIANTS["standard"]
    layout = monitor_array_layout(params)
    conv = monitor_convergence_point(params)
    top = top_monitor_placement(params)
    arr = params.monitors
    half_h = arr.monitor_height_mm / 2.0
    centre = layout.placements["centre"]

    # The flipped panel's physical lowest edge (local +Y after the 180 deg
    # in-plane flip) is anchored exactly to the centre monitor's top front
    # edge: same X, same screen-plane Y, same top-edge Z, zero gap.
    assert top.upside_down is True
    assert top.origin[0] == pytest.approx(centre.monitor_origin[0])
    bottom_edge_centre = _add(top.origin, top.frame[1], half_h)
    centre_top_z = layout.z_mid_mm + half_h
    assert bottom_edge_centre[0] == pytest.approx(centre.monitor_origin[0])
    assert bottom_edge_centre[1] == pytest.approx(centre.monitor_origin[1])
    assert bottom_edge_centre[2] == pytest.approx(centre_top_z + arr.top_monitor_gap_mm, abs=1e-6)
    assert (bottom_edge_centre[1], bottom_edge_centre[2]) == pytest.approx((763.5, 1103.9319), abs=1e-3)
    # The screen-plane centre has moved back with the tilt and down with the head.
    assert top.convergence_point == pytest.approx(conv)
    assert top.origin[1] == pytest.approx(678.87415, abs=1e-3)
    assert top.origin[2] == pytest.approx(1265.5123, abs=1e-3)
    assert top.pitch_down_deg == pytest.approx(27.64277, abs=1e-4)
    assert top.normal == pytest.approx((0.0, -0.8858575, -0.4639575), abs=1e-6)

    # 180 deg in-plane flip relative to the unflipped centre monitor frame:
    # local X reverses (-X -> +X) and local Y points physically down, putting
    # the thick chin/local -Y side at the top.
    assert top.frame[0] == pytest.approx((1.0, 0.0, 0.0))
    assert top.frame[1][2] < 0.0
    assert centre.monitor_frame[0] == pytest.approx((-1.0, 0.0, 0.0))

    # Screen-centre normal ray passes through the lower array's convergence point.
    t = (conv[1] - top.origin[1]) / top.normal[1]
    assert t > 0.0
    assert _add(top.origin, top.normal, t) == pytest.approx(conv, abs=1e-6)

    # Frame is right-handed orthonormal and local Z (back) is opposite the screen normal.
    ex, ey, ez = top.frame
    for vec in (ex, ey, ez):
        assert _dot(vec, vec) == pytest.approx(1.0)
    assert _dot(ex, ey) == pytest.approx(0.0)
    assert _dot(ex, ez) == pytest.approx(0.0)
    assert _dot(ey, ez) == pytest.approx(0.0)
    assert ez == pytest.approx(tuple(-v for v in top.normal))

    # Placed LG 27GP83B-B bodies: bottom edge at 1103.9319, X -17.1..597.1,
    # Y 594.25..806.56 and Z up to 1446.48.
    placed = [
        (inst.group, _placed(inst.body, top.origin, *top.frame))
        for inst in build_monitor_instances(SPEC)
    ]
    boxes = [body.bounding_box() for _, body in placed]
    assert min(b.min.X for b in boxes) == pytest.approx(-17.1, abs=1e-3)
    assert max(b.max.X for b in boxes) == pytest.approx(597.1, abs=1e-3)
    assert min(b.min.Y for b in boxes) == pytest.approx(594.2483, abs=1e-3)
    assert max(b.max.Y for b in boxes) == pytest.approx(806.5578, abs=1e-3)
    assert min(b.min.Z for b in boxes) == pytest.approx(1103.9319, abs=1e-3)
    assert max(b.max.Z for b in boxes) == pytest.approx(1446.4820, abs=1e-3)

    # The active glass sits low in the flipped panel: thin bottom bezel below
    # the screen, thick 20.35 mm chin above it.
    screen_box = next(body.bounding_box() for group, body in placed if group == "screen")
    screen_center_z = (screen_box.min.Z + screen_box.max.Z) / 2.0
    assert screen_center_z == pytest.approx(1260.2711, abs=1e-2)
    assert screen_center_z < top.origin[2]
    assert (screen_box.min.Z - min(b.min.Z for b in boxes)) < (
        max(b.max.Z for b in boxes) - screen_box.max.Z
    )
