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
    # Whole second deck stays within X -10..590, above the Z=360 beam top, and
    # its lowest point just touches the beam top.
    assert min_x == pytest.approx(-10.0, abs=1e-3)
    assert max_x == pytest.approx(590.0, abs=1e-3)
    assert min_z == pytest.approx(360.0, abs=1e-3)
    assert max_z == pytest.approx(542.26, abs=1e-1)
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
    assert params.tilt_deg == 15.0
    assert params.center_y_mm == 1270.0
    assert params.center_x_mm == 290.0
    # Seat-facing (-Y) edge is raised: the low-Y crossbar sits higher than the
    # high-Y crossbar after the tilt.
    low_y_bar = _bbox(by_name, "inverted-deck-crossbar-2")
    high_y_bar = _bbox(by_name, "inverted-deck-crossbar-1")
    assert (low_y_bar[2] + low_y_bar[3]) / 2 < (high_y_bar[2] + high_y_bar[3]) / 2
    assert (low_y_bar[4] + low_y_bar[5]) / 2 > (high_y_bar[4] + high_y_bar[5]) / 2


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
