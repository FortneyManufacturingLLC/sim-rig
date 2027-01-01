# SPDX-License-Identifier: GPL-3.0-only
"""Geometry checks for the carried-over Pro Rig superstructure and rebuild additions."""
from __future__ import annotations

import pytest

from sim_rig.model import build_instances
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


def test_existing_uprights_stay_in_reference_position(by_name) -> None:
    assert _bbox(by_name, "upright-existing-left") == pytest.approx(
        (-40.0, 0.0, 800.0, 880.0, 0.0, 760.0), abs=1e-3
    )
    assert _bbox(by_name, "upright-existing-right") == pytest.approx(
        (580.0, 620.0, 800.0, 880.0, 0.0, 760.0), abs=1e-3
    )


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


def test_donor_front_uprights_sit_in_front_of_chassis_and_pedal_deck(by_name) -> None:
    assert VARIANTS["standard"].front_uprights.y_min_mm == 1450.0
    for name, expected in (
        ("upright-front-left", (-40.0, 0.0, 1450.0, 1530.0, 0.0, 760.0)),
        ("upright-front-right", (580.0, 620.0, 1450.0, 1530.0, 0.0, 760.0)),
    ):
        assert _bbox(by_name, name) == pytest.approx(expected, abs=1e-3)
    # Pedal deck ends at Y = 1450; the front uprights start there (no interference).
    assert _bbox(by_name, "deck-top-plate")[3] == pytest.approx(1450.0, abs=1e-3)
    assert _bbox(by_name, "upright-front-left")[2] == pytest.approx(1450.0, abs=1e-3)
    assert _bbox(by_name, "upright-front-left")[2] >= _bbox(by_name, "deck-top-plate")[3] - 1e-6


def test_wheel_mount_carried_over_and_shifter_side_arm_absent(by_name) -> None:
    assert "wheel-mount-plate" in by_name
    assert "wheel-mount-bracket-left" in by_name
    assert "wheel-mount-bracket-right" in by_name
    plate_bb = _bbox(by_name, "wheel-mount-plate")
    assert plate_bb[0] == pytest.approx(0.0, abs=1e-3)
    assert plate_bb[1] == pytest.approx(580.0, abs=1e-3)
    assert plate_bb[4] == pytest.approx(580.0, abs=1e-3)
    assert plate_bb[5] == pytest.approx(740.0, abs=1e-3)
    assert not any("side-arm" in name or "shifter" in name for name in by_name)


def test_second_pedal_deck_is_above_upper_beams_and_tilted(by_name) -> None:
    deck_names = sorted(name for name in by_name if name.startswith("inverted-deck-"))
    assert deck_names == [
        "inverted-deck-crossbar-1",
        "inverted-deck-crossbar-2",
        "inverted-deck-side-left",
        "inverted-deck-side-right",
        "inverted-deck-top-plate",
    ]
    boxes = [by_name[name].body.bounding_box() for name in deck_names]
    min_x = min(b.min.X for b in boxes)
    max_x = max(b.max.X for b in boxes)
    min_y = min(b.min.Y for b in boxes)
    max_y = max(b.max.Y for b in boxes)
    min_z = min(b.min.Z for b in boxes)
    max_z = max(b.max.Z for b in boxes)
    # Whole second deck stays within X -10..590, is lowered from its old
    # floating Z=360 contact so the lowest bolt slot lines up with the upper
    # beam's top side-face T-slot at Z = 340, and its crossbars still clear the
    # Z=360 beam top.
    assert min_x == pytest.approx(-10.0, abs=1e-3)
    assert max_x == pytest.approx(590.0, abs=1e-3)
    assert min_z == pytest.approx(327.5, abs=1e-3)
    assert max_z == pytest.approx(509.755, abs=1e-2)
    crossbar1 = _bbox(by_name, "inverted-deck-crossbar-1")
    assert crossbar1[4] == pytest.approx(368.998, abs=1e-2)
    assert crossbar1[4] > 360.0
    # The lowest side-plate bolt slot (canonical U=40, V=80, lower arc centre
    # of the 30 mm vertical slot) now aligns with the upper beam's topmost
    # side-face T-slot centre at Z = 360 - 20 = 340.
    params = VARIANTS["standard"].second_deck
    assert params.tilt_deg == 15.0
    assert (params.slot_align_u_mm, params.slot_align_v_mm) == (40.0, 80.0)
    assert params.upper_slot_inset_mm == 20.0
    # Side plate sits outside the upper beam's outer face, overlapping it
    # between Z=327.5 and Z=360 so the beam slot at Z=340 is engaged.
    side = _bbox(by_name, "inverted-deck-side-left")
    assert side[4] < 340.0 < side[5]
    assert _bbox(by_name, "upper-beam-left")[5] == pytest.approx(360.0, abs=1e-3)
    # Tilted 15 deg about X with the deck's 360 mm depth: Y footprint grows by
    # roughly the height times sin(tilt), and stays clear of the front uprights.
    assert min_y == pytest.approx(1056.63, abs=1e-1)
    assert max_y == pytest.approx(1443.87, abs=1e-1)
    assert max_y < _bbox(by_name, "upright-front-left")[2]
    # Side plates are the same part at world left (X -10..0) and right (580..590).
    assert _bbox(by_name, "inverted-deck-side-left")[0] == pytest.approx(-10.0, abs=1e-3)
    assert _bbox(by_name, "inverted-deck-side-right")[1] == pytest.approx(590.0, abs=1e-3)
    # Parameter sanity: 15 deg tilt, 180 deg flip, centre over the deck.
    params = VARIANTS["standard"].second_deck
    # Seat-facing (-Y) edge is raised: the low-Y crossbar sits higher than the
    # high-Y crossbar after the tilt.
    low_y_bar = _bbox(by_name, "inverted-deck-crossbar-2")
    high_y_bar = _bbox(by_name, "inverted-deck-crossbar-1")
    assert (low_y_bar[2] + low_y_bar[3]) / 2 < (high_y_bar[2] + high_y_bar[3]) / 2
    assert (low_y_bar[4] + low_y_bar[5]) / 2 > (high_y_bar[4] + high_y_bar[5]) / 2


def test_monitor_uprights_moved_back_80mm_from_wheel_uprights(by_name) -> None:
    for name, expected in (
        ("monitor-upright-left", (-40.0, 0.0, 960.0, 1040.0, 0.0, 1210.0)),
        ("monitor-upright-right", (580.0, 620.0, 960.0, 1040.0, 0.0, 1210.0)),
    ):
        assert _bbox(by_name, name) == pytest.approx(expected, abs=1e-3)
    # moved back 80 mm: 80 mm clear gap behind the existing wheel uprights (end Y=880)
    assert _bbox(by_name, "monitor-upright-left")[2] - _bbox(
        by_name, "upright-existing-left"
    )[3] == pytest.approx(80.0, abs=1e-3)
    assert _bbox(by_name, "monitor-upright-left")[:2] == pytest.approx(
        _bbox(by_name, "upright-existing-left")[:2], abs=1e-3
    )


def test_monitor_head_unit_refreshed_from_upstream_v045(by_name) -> None:
    # Middle beam behind the monitor uprights (driver face at upright rear Y=1040),
    # refreshed v0.4.5 geometry: 4080 x 1250 centred on X=290 (X -335..915),
    # 80 tall Z 1020..1100, 40 deep Y 1040..1080.
    assert _bbox(by_name, "monitor-crossbar") == pytest.approx(
        (-335.0, 915.0, 1040.0, 1080.0, 1020.0, 1100.0), abs=1e-3
    )
    assert by_name["monitor-crossbar"].part_key == "extrusion-4080-1250"
    # centre VESA plate 2 in (50.8 mm) ahead of the beam driver face: Z 950..1170
    assert _bbox(by_name, "monitor-vesa-centre") == pytest.approx(
        (180.0, 400.0, 985.2, 989.2, 950.0, 1170.0), abs=1e-3
    )
    # plan-traced tapered clamp plates shifted inward with the solved arm pivots:
    # left on top of beam (Z 1100..1106), right underneath (Z 1008..1014)
    left_plate = _bbox(by_name, "monitor-clamp-plate-left")
    assert left_plate == pytest.approx(
        (-218.95, -43.64, 919.17, 1040.0, 1100.0, 1106.0), abs=0.05
    )
    right_plate = _bbox(by_name, "monitor-clamp-plate-right")
    assert right_plate == pytest.approx(
        (623.64, 798.95, 919.17, 1040.0, 1008.0, 1014.0), abs=0.05
    )
    # 8 clamp brackets (2 legs + bolt each) and 2 pivot bolts + 2 arms
    for i in range(1, 9):
        assert f"monitor-clamp-bracket-h-{i:02d}" in by_name
        assert f"monitor-clamp-bracket-v-{i:02d}" in by_name
        assert f"monitor-clamp-bolt-{i:02d}" in by_name
    for side in ("left", "right"):
        arm = _bbox(by_name, f"monitor-arm-{side}")
        assert arm[4] == pytest.approx(1020.0, abs=1e-3)
        assert arm[5] == pytest.approx(1100.0, abs=1e-3)
        pivot = _bbox(by_name, f"monitor-pivot-bolt-{side}")
        assert pivot[4] == pytest.approx(970.0, abs=1e-3)
        assert pivot[5] == pytest.approx(1066.0, abs=1e-3)
        # outer VESA plate sits near the arm's outboard span, Z 950..1170
        vesa = _bbox(by_name, f"monitor-vesa-{side}")
        assert vesa[4] == pytest.approx(950.0, abs=1e-3)
        assert vesa[5] == pytest.approx(1170.0, abs=1e-3)
    # side monitors / arms / plates now at 45 deg, set so the monitor edges meet;
    # model bbox is set by the side arm outboard ends
    assert _bbox(by_name, "monitor-vesa-left") == pytest.approx(
        (-358.49, -200.10, 672.19, 830.59, 950.0, 1170.0), abs=0.05
    )
    assert _bbox(by_name, "monitor-vesa-right") == pytest.approx(
        (780.10, 938.49, 672.19, 830.59, 950.0, 1170.0), abs=0.05
    )
    assert _bbox(by_name, "monitor-arm-left")[0] == pytest.approx(-580.7291, abs=0.05)
    assert _bbox(by_name, "monitor-arm-right")[1] == pytest.approx(1160.7291, abs=0.05)
    # complete 36-body monitor group (2 uprights + 34 head pieces), no donor feet
    monitor_names = sorted(name for name in by_name if name.startswith("monitor-"))
    assert len(monitor_names) == 36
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


def test_six_supports_carry_the_upper_40120_beams(by_name) -> None:
    uprights = sorted(n for n in by_name if n.startswith("upright-"))
    assert uprights == [
        "upright-existing-left",
        "upright-existing-right",
        "upright-front-left",
        "upright-front-right",
        "upright-rear-left",
        "upright-rear-right",
    ]
    # together with the monitor stand pair (8 4080 uprights total)
    assert len([n for n in by_name if n.startswith("monitor-upright-")]) == 2
    assert PROFILES["4080"].width_mm == 80.0
    assert PROFILES["4080"].height_mm == 40.0
    assert PROFILES["40120"].width_mm == 120.0


def test_beam_plexi_runs_tile_from_rear_upright_to_wheel_and_pedal_deck(by_name) -> None:
    beam_panels = {
        n: by_name[n]
        for n in by_name
        if n.startswith("plexi-") and "-vertical-" not in n
    }
    assert len(beam_panels) == 24
    # per side: 5 outer panels (4x160 + 80) and 7 inner panels (6x160 + 50)
    for side, x_outer, x_inner in (
        ("left", (-3.0, 0.0), (40.0, 43.0)),
        ("right", (580.0, 583.0), (537.0, 540.0)),
    ):
        outer = [beam_panels[f"plexi-{side}-outer-{i:02d}"] for i in range(1, 6)]
        inner = [beam_panels[f"plexi-{side}-inner-{i:02d}"] for i in range(1, 8)]
        assert len(outer) == 5 and len(inner) == 7
        for panel in outer:
            bb = panel.body.bounding_box()
            assert (bb.min.X, bb.max.X) == pytest.approx(x_outer, abs=1e-3)
            assert (bb.min.Z, bb.max.Z) == pytest.approx((80.0, 280.0), abs=1e-3)
        for panel in inner:
            bb = panel.body.bounding_box()
            assert (bb.min.X, bb.max.X) == pytest.approx(x_inner, abs=1e-3)
            assert (bb.min.Z, bb.max.Z) == pytest.approx((80.0, 280.0), abs=1e-3)
        # outer run: against rear upright (Y=80) to wheel upright (Y=800)
        ys = sorted(p.body.bounding_box().min.Y for p in outer)
        assert ys[0] == pytest.approx(80.0, abs=1e-3)
        assert max(p.body.bounding_box().max.Y for p in outer) == pytest.approx(800.0, abs=1e-3)
        edges = sorted(
            (p.body.bounding_box().min.Y, p.body.bounding_box().max.Y) for p in outer
        )
        for (a0, a1), (b0, b1) in zip(edges, edges[1:]):
            assert b0 == pytest.approx(a1, abs=1e-6)
        # inner run: against rear upright (Y=80) to front edge of floor pedal deck (Y=1090)
        edges = sorted(
            (p.body.bounding_box().min.Y, p.body.bounding_box().max.Y) for p in inner
        )
        assert edges[0][0] == pytest.approx(80.0, abs=1e-3)
        assert edges[-1][1] == pytest.approx(1090.0, abs=1e-3)
        for (a0, a1), (b0, b1) in zip(edges, edges[1:]):
            assert b0 == pytest.approx(a1, abs=1e-6)
    # 160 panels (4+6 per side = 20), 80 fillers (2), 50 fillers (2)
    assert sum(p.part_key == "plexi-panel-200x160x3" for p in beam_panels.values()) == 20
    assert sum(p.part_key == "plexi-panel-200x80x3" for p in beam_panels.values()) == 2
    assert sum(p.part_key == "plexi-panel-200x50x3" for p in beam_panels.values()) == 2
    # 40 mm clear channel between outer and inner sheets on each side
    assert _bbox(by_name, "plexi-left-inner-01")[0] - _bbox(by_name, "plexi-left-outer-01")[1] == pytest.approx(40.0, abs=1e-3)
    assert _bbox(by_name, "plexi-right-outer-01")[0] - _bbox(by_name, "plexi-right-inner-01")[1] == pytest.approx(40.0, abs=1e-3)
    # full panels: 6 box faces + 4 hole cylinders = 10 faces; 50 filler: 6 + 2 = 8
    assert len(by_name["plexi-left-outer-01"].body.faces()) == 10
    assert len(by_name["plexi-left-outer-05"].body.faces()) == 10
    assert len(by_name["plexi-left-inner-07"].body.faces()) == 8


def test_vertical_plexi_sheets_enclosed_between_wheel_and_monitor_uprights(by_name) -> None:
    expected = {
        "plexi-vertical-left-outer": (-43.0, -40.0, 840.0, 1000.0, 0.0, 760.0),
        "plexi-vertical-right-outer": (620.0, 623.0, 840.0, 1000.0, 0.0, 760.0),
        "plexi-vertical-left-inner": (0.0, 3.0, 840.0, 1000.0, 360.0, 760.0),
        "plexi-vertical-right-inner": (577.0, 580.0, 840.0, 1000.0, 360.0, 760.0),
    }
    for name, bbox in expected.items():
        assert _bbox(by_name, name) == pytest.approx(bbox, abs=1e-3)
    # 160 mm wide = 80 mm wheel/monitor gap + 40 mm overlap onto each upright
    for name in expected:
        bb = _bbox(by_name, name)
        assert bb[3] - bb[2] == pytest.approx(160.0, abs=1e-3)
    # outer starts at floor; inner starts at top of upper 40120 (Z 360); both end at wheel upright top 760
    assert _bbox(by_name, "plexi-vertical-left-outer")[4] == pytest.approx(0.0, abs=1e-3)
    assert _bbox(by_name, "plexi-vertical-left-inner")[4] == pytest.approx(360.0, abs=1e-3)
    assert _bbox(by_name, "upright-existing-left")[5] == pytest.approx(760.0, abs=1e-3)
    # hole counts: outer 5 rows x 2 cols = 10 (16 faces), inner 3 rows x 2 cols = 6 (12 faces)
    assert len(by_name["plexi-vertical-left-outer"].body.faces()) == 16
    assert len(by_name["plexi-vertical-left-inner"].body.faces()) == 12
    assert by_name["plexi-vertical-left-outer"].part_key == "plexi-vertical-760x160x3"
    assert by_name["plexi-vertical-left-inner"].part_key == "plexi-vertical-400x160x3"
    # 40 mm gaps/channels: left outer sheet at X -43..-40 outside uprights, inner at X 0..3
    assert _bbox(by_name, "plexi-vertical-left-outer")[1] == pytest.approx(
        _bbox(by_name, "upright-existing-left")[0], abs=1e-3
    )
    assert _bbox(by_name, "plexi-vertical-left-inner")[0] == pytest.approx(
        _bbox(by_name, "upright-existing-left")[1], abs=1e-3
    )
    # total plexi sheets: 24 beam panels + 4 vertical sheets = 28
    assert len([n for n in by_name if n.startswith("plexi-")]) == 28
