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


def test_monitor_head_unit_mounted_behind_uprights(by_name) -> None:
    # Crossbar sits behind the monitor uprights (front face at upright rear Y=1040),
    # not between them: stock 805 length centred on X=290, 80 tall Z, 40 deep Y.
    assert _bbox(by_name, "monitor-crossbar") == pytest.approx(
        (-112.5, 692.5, 1040.0, 1080.0, 1020.0, 1100.0), abs=1e-3
    )
    assert _bbox(by_name, "monitor-vesa-centre") == pytest.approx(
        (180.0, 400.0, 1036.0, 1040.0, 950.0, 1170.0), abs=1e-3
    )
    # clamp plates + arms are all behind the uprights plane, arms swing 20 deg out
    for name in ("monitor-clamp-plate-top-left", "monitor-clamp-plate-bottom-right"):
        bb = _bbox(by_name, name)
        assert (bb[2] + bb[3]) / 2 == pytest.approx(1060.0, abs=1e-3)
        assert bb[1] - bb[0] == pytest.approx(160.0, abs=1e-3)
        assert bb[3] - bb[2] == pytest.approx(130.0, abs=1e-3)
        assert bb[5] - bb[4] == pytest.approx(6.0, abs=1e-3)
    for side in ("left", "right"):
        arm = _bbox(by_name, f"monitor-arm-{side}")
        assert arm[4] == pytest.approx(1020.0, abs=1e-3)
        assert arm[5] == pytest.approx(1100.0, abs=1e-3)
        # outer VESA plate sits at the forward arm end, outside the frame width
        vesa = _bbox(by_name, f"monitor-vesa-{side}")
        assert vesa[4] == pytest.approx(950.0, abs=1e-3)
        assert vesa[5] == pytest.approx(1170.0, abs=1e-3)
        if side == "left":
            assert vesa[1] < 0.0
        else:
            assert vesa[0] > 580.0
    # complete 18-body monitor group, no donor feet carried over
    monitor_names = sorted(name for name in by_name if name.startswith("monitor-"))
    assert len(monitor_names) == 18
    assert not any("foot" in name for name in monitor_names)
    # overall width matches the stock triple monitor stand (1410 mm)
    boxes = [by_name[name].body.bounding_box() for name in monitor_names]
    assert min(b.min.X for b in boxes) == pytest.approx(-414.9219, abs=1e-2)
    assert max(b.max.X for b in boxes) == pytest.approx(994.9219, abs=1e-2)


def test_plexi_panels_enclose_40mm_cable_channel(by_name) -> None:
    expected = {
        "plexi-panel-left-outer": (-3.0, 0.0, 620.0, 780.0, 80.0, 280.0),
        "plexi-panel-left-inner": (40.0, 43.0, 620.0, 780.0, 80.0, 280.0),
        "plexi-panel-right-inner": (537.0, 540.0, 620.0, 780.0, 80.0, 280.0),
        "plexi-panel-right-outer": (580.0, 583.0, 620.0, 780.0, 80.0, 280.0),
    }
    panels = sorted(name for name in by_name if name.startswith("plexi-panel-"))
    assert panels == sorted(expected)
    for name, bbox in expected.items():
        assert _bbox(by_name, name) == pytest.approx(bbox, abs=1e-3)
        body = by_name[name].body
        assert body.volume == pytest.approx(95601.8031, rel=1e-5)
        assert len(body.faces()) == 10  # 6 box faces + 4 bolt-hole cylinders
    # 120 mm beam gap + 40 mm overlap onto each beam = 200 mm tall (80 taller
    # than the gap), 160 mm front-to-back, 3 mm sheet.
    gap = _bbox(by_name, "upper-beam-left")[4] - _bbox(by_name, "rail-left-40120")[5]
    assert gap == pytest.approx(120.0, abs=1e-3)
    panel = by_name["plexi-panel-left-outer"].body.bounding_box()
    assert panel.size.Y == pytest.approx(160.0, abs=1e-3)
    assert panel.size.Z == pytest.approx(gap + 80.0, abs=1e-3)
    assert panel.size.X == pytest.approx(3.0, abs=1e-3)
    # 40 mm clear channel between each outer and inner sheet, open gap Z 120..240.
    left_outer = _bbox(by_name, "plexi-panel-left-outer")
    left_inner = _bbox(by_name, "plexi-panel-left-inner")
    assert left_inner[0] - left_outer[1] == pytest.approx(40.0, abs=1e-3)
    right_outer = _bbox(by_name, "plexi-panel-right-outer")
    right_inner = _bbox(by_name, "plexi-panel-right-inner")
    assert right_outer[0] - right_inner[1] == pytest.approx(40.0, abs=1e-3)


def test_six_supports_plan_four_modelled_so_far(by_name) -> None:
    uprights = [n for n in by_name if n.startswith("upright-")]
    assert sorted(uprights) == [
        "upright-existing-left",
        "upright-existing-right",
        "upright-front-left",
        "upright-front-right",
    ]
    # Remaining rear pair is still TBD (no rear support geometry yet).
    assert not any("rear" in name for name in by_name)
    assert PROFILES["4080"].width_mm == 80.0
    assert PROFILES["4080"].height_mm == 40.0
    assert PROFILES["40120"].width_mm == 120.0
