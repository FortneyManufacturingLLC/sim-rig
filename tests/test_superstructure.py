# SPDX-License-Identifier: GPL-3.0-only
"""Geometry checks for the carried-over Pro Rig superstructure and rebuild additions."""
from __future__ import annotations

import pytest

from sim_rig.model import build_instances
from sim_rig.params import PROFILES, VARIANTS


@pytest.fixture(scope="module")
def instances():
    return {inst.name: inst for inst in build_instances(VARIANTS["standard"])}


def _bbox(instances, name):
    bb = instances[name].body.bounding_box()
    return (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)


def test_existing_uprights_stay_in_reference_position(instances) -> None:
    assert _bbox(instances, "upright-existing-left") == pytest.approx(
        (-40.0, 0.0, 800.0, 880.0, 0.0, 760.0), abs=1e-3
    )
    assert _bbox(instances, "upright-existing-right") == pytest.approx(
        (580.0, 620.0, 800.0, 880.0, 0.0, 760.0), abs=1e-3
    )


def test_upper_40120_side_beams_top_at_360(instances) -> None:
    top = VARIANTS["standard"].upper_layer.top_z_mm
    assert top == 360.0
    assert _bbox(instances, "upper-beam-left") == pytest.approx(
        (0.0, 40.0, 0.0, 1450.0, 240.0, 360.0), abs=1e-3
    )
    assert _bbox(instances, "upper-beam-right") == pytest.approx(
        (540.0, 580.0, 0.0, 1450.0, 240.0, 360.0), abs=1e-3
    )


def test_upper_front_crossmember_only_kept_front_span(instances) -> None:
    assert _bbox(instances, "upper-front-crossmember") == pytest.approx(
        (40.0, 540.0, 1410.0, 1450.0, 240.0, 360.0), abs=1e-3
    )
    # The donor's other two crossmembers (middle / rear) are omitted so the
    # seat area stays clear: only one upper 40120 x 500 member exists.
    upper_500 = [
        inst
        for inst in instances.values()
        if inst.part_key == "extrusion-40120-500"
        and inst.name.startswith("upper-")
    ]
    assert [inst.name for inst in upper_500] == ["upper-front-crossmember"]


def test_donor_front_uprights_at_outer_front_corners(instances) -> None:
    for name, expected in (
        ("upright-front-left", (-40.0, 0.0, 1370.0, 1450.0, 0.0, 760.0)),
        ("upright-front-right", (580.0, 620.0, 1370.0, 1450.0, 0.0, 760.0)),
    ):
        assert _bbox(instances, name) == pytest.approx(expected, abs=1e-3)


def test_wheel_mount_carried_over_and_shifter_side_arm_absent(instances) -> None:
    assert "wheel-mount-plate" in instances
    assert "wheel-mount-bracket-left" in instances
    assert "wheel-mount-bracket-right" in instances
    plate_bb = _bbox(instances, "wheel-mount-plate")
    # vertical trapezoid plate in the XZ-ish plane between the front uprights
    assert plate_bb[0] == pytest.approx(0.0, abs=1e-3)
    assert plate_bb[1] == pytest.approx(580.0, abs=1e-3)
    assert plate_bb[4] == pytest.approx(580.0, abs=1e-3)
    assert plate_bb[5] == pytest.approx(740.0, abs=1e-3)
    assert not any("side-arm" in name or "shifter" in name for name in instances)


def test_six_supports_plan_four_modelled_so_far(instances) -> None:
    uprights = [n for n in instances if n.startswith("upright-")]
    assert sorted(uprights) == [
        "upright-existing-left",
        "upright-existing-right",
        "upright-front-left",
        "upright-front-right",
    ]
    # Remaining rear pair is still TBD (no rear support geometry yet).
    assert not any("rear" in name for name in instances)
    assert PROFILES["4080"].width_mm == 80.0
    assert PROFILES["4080"].height_mm == 40.0
    assert PROFILES["40120"].width_mm == 120.0
