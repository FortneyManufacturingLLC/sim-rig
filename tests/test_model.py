# SPDX-License-Identifier: GPL-3.0-only
"""Assembly-level checks for the Fortney Sim Rig."""
from __future__ import annotations

from collections import Counter

import pytest

from sim_rig.model import bom, build_assembly, build_instances, build_parts
from sim_rig.params import VARIANTS

EXPECTED_QUANTITIES = {
    "extrusion-40120-1450": 4,
    "extrusion-40120-500": 4,
    "extrusion-4040-580": 2,
    "extrusion-4080-760": 4,
    "plate-side": 2,
    "plate-top": 1,
    "plate-wheel-mount": 1,
    "bracket-wheel-mount": 2,
}


def test_bom_quantities() -> None:
    rows = bom(VARIANTS["standard"])
    assert {row["part"]: row["quantity"] for row in rows} == EXPECTED_QUANTITIES
    assert sum(row["quantity"] for row in rows) == 20


def test_instances_cover_every_body_once() -> None:
    instances = build_instances(VARIANTS["standard"])
    assert len(instances) == 20
    assert Counter(inst.part_key for inst in instances) == EXPECTED_QUANTITIES
    assert len({inst.name for inst in instances}) == 20
    assert all(len(inst.body.solids()) == 1 for inst in instances)


def test_unique_parts() -> None:
    parts = build_parts(VARIANTS["standard"])
    assert set(parts) == set(EXPECTED_QUANTITIES)
    assert all(len(part.solids()) == 1 and part.is_valid for part in parts.values())


def test_assembly_envelope_and_volume() -> None:
    assembly = build_assembly(VARIANTS["standard"])
    solids = assembly.solids()
    assert len(solids) == 20
    bb = assembly.bounding_box()
    assert bb.min.X == pytest.approx(-40.0, abs=1e-3)
    assert bb.min.Y == pytest.approx(0.0, abs=1e-3)
    assert bb.min.Z == pytest.approx(0.0, abs=1e-3)
    assert bb.max.X == pytest.approx(620.0, abs=1e-3)
    assert bb.max.Y == pytest.approx(1450.0, abs=1e-3)
    assert bb.max.Z == pytest.approx(760.0, abs=1e-3)
    assert (bb.size.X, bb.size.Y, bb.size.Z) == pytest.approx(
        (660.0, 1450.0, 760.0), abs=1e-3
    )

    total = sum(solid.volume for solid in solids)
    assert total == pytest.approx(22019932.2843, rel=1e-6)
