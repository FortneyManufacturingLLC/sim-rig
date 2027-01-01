# SPDX-License-Identifier: GPL-3.0-only
"""Geometry checks for the carried-over Pro Rig superstructure and rebuild additions."""
from __future__ import annotations

import pytest

from sim_rig.model import (
    build_instances,
    monitor_center_z_mm,
    monitor_array_layout,
    wheel_mount_top_z_mm,
)
from sim_rig.params import PROFILES, VARIANTS


@pytest.fixture(scope="module")
def instances():
    return build_instances(VARIANTS["standard"])


@pytest.fixture(scope="module")
def by_name(instances):
    return {inst.name: inst for inst in instances}


def _bbox(instances, name):
    bb = instances[name].body.bounding_box()
    return (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)


def test_shared_uprights_replace_wheel_and_monitor_pairs(by_name) -> None:
    for name, expected in (
        ("upright-shared-left", (-40.0, 0.0, 800.0, 880.0, 0.0, 1210.0)),
        ("upright-shared-right", (580.0, 620.0, 800.0, 880.0, 0.0, 1210.0)),
    ):
        assert _bbox(by_name, name) == pytest.approx(expected, abs=1e-3)
    # no separate wheel (760 tall) or monitor (960..1040) upright pairs remain
    assert not any(n.startswith("upright-existing") for n in by_name)
    assert not any(n.startswith("monitor-upright") for n in by_name)
    assert _bbox(by_name, "upright-shared-left")[5] == pytest.approx(1210.0, abs=1e-3)


def test_upper_40120_side_beams_top_at_360(by_name) -> None:
    top = VARIANTS["standard"].upper_layer.top_z_mm
    assert top == 360.0
    assert _bbox(by_name, "upper-beam-left") == pytest.approx(
        (0.0, 40.0, 0.0, 1450.0, 240.0, 360.0), abs=1e-3
    )
    assert _bbox(by_name, "upper-beam-right") == pytest.approx(
        (540.0, 580.0, 0.0, 1450.0, 240.0, 360.0), abs=1e-3
    )


def test_upper_front_crossmember_only_kept_front_span(by_name) -> None:
    assert _bbox(by_name, "upper-front-crossmember") == pytest.approx(
        (40.0, 540.0, 1410.0, 1450.0, 240.0, 360.0), abs=1e-3
    )
    # The donor's other two crossmembers (middle / rear) are omitted so the
    # seat area stays clear: only one upper 40120 x 500 member exists.
    upper_500 = [
        inst
        for inst in by_name.values()
        if inst.part_key == "extrusion-40120-500"
        and inst.name.startswith("upper-")
    ]
    assert [inst.name for inst in upper_500] == ["upper-front-crossmember"]


def test_floor_pedal_deck_shifted_80_and_short_front_uprights_at_chassis_front(by_name) -> None:
    params = VARIANTS["standard"]
    assert params.deck_y0_mm == 1010.0
    assert params.front_uprights.y_min_mm == 1370.0
    assert params.front_uprights.length_mm == 360.0
    # floor pedal deck slid 80 mm rearward: Y 1010..1370
    assert _bbox(by_name, "deck-top-plate") == pytest.approx(
        (-10.0, 590.0, 1010.0, 1370.0, 160.0, 170.0), abs=1e-3
    )
    for side, x0, x1 in (("left", -10.0, 0.0), ("right", 580.0, 590.0)):
        assert _bbox(by_name, f"side-plate-{side}") == pytest.approx(
            (x0, x1, 1010.0, 1370.0, 0.0, 160.0), abs=1e-3
        )
    assert _bbox(by_name, "deck-crossbar-4040-1") == pytest.approx(
        (0.0, 580.0, 1010.0, 1050.0, 120.0, 160.0), abs=1e-3
    )
    assert _bbox(by_name, "deck-crossbar-4040-2") == pytest.approx(
        (0.0, 580.0, 1330.0, 1370.0, 120.0, 160.0), abs=1e-3
    )
    # front uprights came back 80 mm to the chassis front and were shortened from
    # 760 to 360 mm: Y 1370..1450, Z 0..360, same 4080 x 360 as the rear uprights
    for name, expected in (
        ("upright-front-left", (-40.0, 0.0, 1370.0, 1450.0, 0.0, 360.0)),
        ("upright-front-right", (580.0, 620.0, 1370.0, 1450.0, 0.0, 360.0)),
    ):
        assert _bbox(by_name, name) == pytest.approx(expected, abs=1e-3)
        assert by_name[name].part_key == "extrusion-4080-360"
    # deck front edge meets the front uprights without interference
    assert _bbox(by_name, "deck-top-plate")[3] == pytest.approx(1370.0, abs=1e-3)
    assert _bbox(by_name, "upright-front-left")[2] == pytest.approx(1370.0, abs=1e-3)


def test_wheel_mount_carried_over_tilted_up_10_deg_and_shifter_side_arm_absent(by_name) -> None:
    params = VARIANTS["standard"]
    wm = params.wheel_mount
    assert wm.tilt_up_deg == 10.0
    assert wm.tilt_shift_y_mm == -1.0
    assert "wheel-mount-plate" in by_name
    assert "wheel-mount-bracket-left" in by_name
    assert "wheel-mount-bracket-right" in by_name
    plate_bb = _bbox(by_name, "wheel-mount-plate")
    assert plate_bb == pytest.approx(
        (0.0, 580.0, 657.14, 748.08, 579.546, 739.132), abs=0.05
    )
    assert _bbox(by_name, "wheel-mount-bracket-left") == pytest.approx(
        (-6.0, 6.0, 667.194, 799.664, 549.69, 673.238), abs=0.05
    )
    assert _bbox(by_name, "wheel-mount-bracket-right") == pytest.approx(
        (574.0, 586.0, 667.194, 799.664, 549.69, 673.238), abs=0.05
    )
    # wheel mount top defines the reference plane for the dropped monitors
    assert wheel_mount_top_z_mm(params) == pytest.approx(739.1319, abs=0.01)
    assert plate_bb[5] == pytest.approx(wheel_mount_top_z_mm(params), abs=1e-6)
    # tilted brackets stay just clear of the shared uprights (Y >= 800)
    assert _bbox(by_name, "wheel-mount-bracket-left")[3] < 800.0
    assert _bbox(by_name, "wheel-mount-bracket-right")[3] < 800.0
    assert not any("side-arm" in name or "shifter" in name for name in by_name)


def test_top_pedal_deck_removed(by_name) -> None:
    assert not any("inverted-deck" in name or "second-deck" in name for name in by_name)
    assert not hasattr(VARIANTS["standard"], "second_deck")
    # only the floor pedal deck remains: 2 side plates, 1 top plate, 2 crossbars
    assert len([n for n in by_name if n.startswith("deck-crossbar-")]) == 2


def test_monitor_head_moved_back_120_and_dropped_to_wheel_mount_top(by_name) -> None:
    params = VARIANTS["standard"]
    # Middle beam on the REAR face of the shared tall uprights: 4080 x 1250
    # centred on X=290 (X -335..915), 40 deep Y 880..920 (behind uprights Y 800..880),
    # Z solved so the lower monitors' bottom edge equals the wheel-mount top.
    assert _bbox(by_name, "monitor-crossbar") == pytest.approx(
        (-335.0, 915.0, 880.0, 920.0, 881.532, 961.532), abs=0.05
    )
    assert by_name["monitor-crossbar"].part_key == "extrusion-4080-1250"
    # centre VESA plate 2 in (50.8 mm) ahead of the beam face
    assert _bbox(by_name, "monitor-vesa-centre") == pytest.approx(
        (180.0, 400.0, 825.2, 829.2, 811.532, 1031.532), abs=0.05
    )
    # plan-traced tapered clamp plates shifted inward with solved arm pivots
    assert _bbox(by_name, "monitor-clamp-plate-left") == pytest.approx(
        (-218.953, -43.64, 759.174, 880.0, 961.532, 967.532), abs=0.05
    )
    assert _bbox(by_name, "monitor-clamp-plate-right") == pytest.approx(
        (623.64, 798.953, 759.174, 880.0, 869.532, 875.532), abs=0.05
    )
    for i in range(1, 9):
        assert f"monitor-clamp-bracket-h-{i:02d}" in by_name
        assert f"monitor-clamp-bracket-v-{i:02d}" in by_name
        assert f"monitor-clamp-bolt-{i:02d}" in by_name
    for side in ("left", "right"):
        arm = _bbox(by_name, f"monitor-arm-{side}")
        assert arm[4] == pytest.approx(881.532, abs=0.01)
        assert arm[5] == pytest.approx(961.532, abs=0.01)
        pivot = _bbox(by_name, f"monitor-pivot-bolt-{side}")
        assert pivot[4] == pytest.approx(831.532, abs=0.01)
        assert pivot[5] == pytest.approx(927.532, abs=0.01)
        vesa = _bbox(by_name, f"monitor-vesa-{side}")
        assert vesa[4] == pytest.approx(811.532, abs=0.01)
        assert vesa[5] == pytest.approx(1031.532, abs=0.01)
    # side monitors / arms / plates at 45 deg; model bbox set by arm outboard ends
    assert _bbox(by_name, "monitor-vesa-left") == pytest.approx(
        (-358.491, -200.099, 512.194, 670.586, 811.532, 1031.532), abs=0.05
    )
    assert _bbox(by_name, "monitor-vesa-right") == pytest.approx(
        (780.099, 938.491, 512.194, 670.586, 811.532, 1031.532), abs=0.05
    )
    assert _bbox(by_name, "monitor-arm-left")[0] == pytest.approx(-580.7291, abs=0.05)
    assert _bbox(by_name, "monitor-arm-right")[1] == pytest.approx(1160.7291, abs=0.05)
    # monitor centre solved from the tilted wheel-mount top
    assert monitor_center_z_mm(params) == pytest.approx(921.5319, abs=0.01)
    layout = monitor_array_layout(params)
    assert layout.z_mid_mm == pytest.approx(921.5319, abs=0.01)
    for name in ("centre", "left", "right"):
        place = layout.placements[name]
        assert place.monitor_origin[2] - params.monitors.monitor_height_mm / 2.0 == pytest.approx(
            wheel_mount_top_z_mm(params), abs=1e-6
        )
    # complete 34-body monitor head group (uprights are shared nodes)
    monitor_names = sorted(name for name in by_name if name.startswith("monitor-"))
    assert len(monitor_names) == 34
    assert not any("foot" in name for name in monitor_names)
    boxes = [by_name[name].body.bounding_box() for name in monitor_names]
    assert min(b.min.X for b in boxes) == pytest.approx(-580.7291, abs=0.05)
    assert max(b.max.X for b in boxes) == pytest.approx(1160.7291, abs=0.05)


def test_rear_4080_uprights_reach_top_of_upper_40120(by_name) -> None:
    for name, expected in (
        ("upright-rear-left", (-40.0, 0.0, 0.0, 80.0, 0.0, 360.0)),
        ("upright-rear-right", (580.0, 620.0, 0.0, 80.0, 0.0, 360.0)),
    ):
        assert _bbox(by_name, name) == pytest.approx(expected, abs=1e-3)
    assert _bbox(by_name, "upper-beam-left")[5] == pytest.approx(360.0, abs=1e-3)
    assert _bbox(by_name, "upright-rear-left")[5] == pytest.approx(360.0, abs=1e-3)
    # front uprights are now the same 360 mm height
    assert _bbox(by_name, "upright-front-left")[5] == pytest.approx(360.0, abs=1e-3)


def test_six_supports_carry_the_upper_40120_beams(by_name) -> None:
    uprights = sorted(n for n in by_name if n.startswith("upright-"))
    assert uprights == [
        "upright-front-left",
        "upright-front-right",
        "upright-rear-left",
        "upright-rear-right",
        "upright-shared-left",
        "upright-shared-right",
    ]
    # the shared pair replaces both old wheel (760) and monitor upright pairs
    assert not any(n.startswith("monitor-upright-") for n in by_name)
    assert PROFILES["4080"].width_mm == 80.0
    assert PROFILES["4080"].height_mm == 40.0
    assert PROFILES["40120"].width_mm == 120.0


def test_beam_plexi_runs_tile_from_rear_upright_to_wheel_and_pedal_deck(by_name) -> None:
    beam_panels = {
        n: by_name[n]
        for n in by_name
        if n.startswith("plexi-") and "-vertical-" not in n
    }
    assert len(beam_panels) == 22
    # per side: 5 outer panels (4x160 + 80) and 6 inner panels (5x160 + 130)
    for side, x_outer, x_inner in (
        ("left", (-3.0, 0.0), (40.0, 43.0)),
        ("right", (580.0, 583.0), (537.0, 540.0)),
    ):
        outer = [beam_panels[f"plexi-{side}-outer-{i:02d}"] for i in range(1, 6)]
        inner = [beam_panels[f"plexi-{side}-inner-{i:02d}"] for i in range(1, 7)]
        assert len(outer) == 5 and len(inner) == 6
        for panel in outer:
            bb = panel.body.bounding_box()
            assert (bb.min.X, bb.max.X) == pytest.approx(x_outer, abs=1e-3)
            assert (bb.min.Z, bb.max.Z) == pytest.approx((80.0, 280.0), abs=1e-3)
        for panel in inner:
            bb = panel.body.bounding_box()
            assert (bb.min.X, bb.max.X) == pytest.approx(x_inner, abs=1e-3)
            assert (bb.min.Z, bb.max.Z) == pytest.approx((80.0, 280.0), abs=1e-3)
        # outer run: against rear upright (Y=80) to wheel upright (Y=800)
        edges = sorted(
            (p.body.bounding_box().min.Y, p.body.bounding_box().max.Y) for p in outer
        )
        assert edges[0][0] == pytest.approx(80.0, abs=1e-3)
        assert edges[-1][1] == pytest.approx(800.0, abs=1e-3)
        for (a0, a1), (b0, b1) in zip(edges, edges[1:]):
            assert b0 == pytest.approx(a1, abs=1e-6)
        # inner run: against rear upright (Y=80) to front edge of floor pedal deck (Y=1010)
        edges = sorted(
            (p.body.bounding_box().min.Y, p.body.bounding_box().max.Y) for p in inner
        )
        assert edges[0][0] == pytest.approx(80.0, abs=1e-3)
        assert edges[-1][1] == pytest.approx(1010.0, abs=1e-3)
        for (a0, a1), (b0, b1) in zip(edges, edges[1:]):
            assert b0 == pytest.approx(a1, abs=1e-6)
    # 160 panels (4+5 per side = 18), 80 fillers (2), 130 fillers (2)
    assert sum(p.part_key == "plexi-panel-200x160x3" for p in beam_panels.values()) == 18
    assert sum(p.part_key == "plexi-panel-200x80x3" for p in beam_panels.values()) == 2
    assert sum(p.part_key == "plexi-panel-200x130x3" for p in beam_panels.values()) == 2
    # 40 mm clear channel between outer and inner sheets on each side
    assert _bbox(by_name, "plexi-left-inner-01")[0] - _bbox(by_name, "plexi-left-outer-01")[1] == pytest.approx(40.0, abs=1e-3)
    assert _bbox(by_name, "plexi-right-outer-01")[0] - _bbox(by_name, "plexi-right-inner-01")[1] == pytest.approx(40.0, abs=1e-3)
    # full 160/130 panels: 6 box faces + 4 hole cylinders = 10 faces; 80 filler: 10 too
    assert len(by_name["plexi-left-outer-01"].body.faces()) == 10
    assert len(by_name["plexi-left-outer-05"].body.faces()) == 10
    assert len(by_name["plexi-left-inner-06"].body.faces()) == 10


def test_plexi_is_only_the_22_beam_panels_with_no_vertical_sheets(by_name) -> None:
    # merging the wheel/monitor upright pairs removes the gap the four vertical
    # between-upright sheets used to close; only the 22 beam-gap panels remain
    assert not any("vertical" in n for n in by_name if n.startswith("plexi-"))
    assert len([n for n in by_name if n.startswith("plexi-")]) == 22
    beam_panels = sorted(n for n in by_name if n.startswith("plexi-"))
    assert len(beam_panels) == 22
