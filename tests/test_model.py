# SPDX-License-Identifier: GPL-3.0-only
"""Assembly-level checks for the Fortney Sim Rig."""
from __future__ import annotations

from collections import Counter

import pytest

from sim_rig.model import bom, build_assembly, build_instances, build_parts
from sim_rig.params import VARIANTS

EXPECTED_QUANTITIES = {
    "bolt-monitor-clamp": 8,
    "bolt-monitor-pivot": 2,
    "bracket-monitor-clamp-h": 8,
    "bracket-monitor-clamp-v": 8,
    "bracket-wheel-mount": 2,
    "extrusion-40120-1450": 4,
    "extrusion-40120-500": 4,
    "extrusion-4040-580": 4,
    "extrusion-4080-1210": 2,
    "extrusion-4080-1250": 1,
    "extrusion-4080-360": 2,
    "extrusion-4080-580": 2,
    "extrusion-4080-760": 4,
    "plate-monitor-clamp-left": 1,
    "plate-monitor-clamp-right": 1,
    "plate-side": 4,
    "plate-top": 2,
    "plate-vesa-220": 3,
    "plate-wheel-mount": 1,
    "plexi-panel-200x160x3": 20,
    "plexi-panel-200x50x3": 2,
    "plexi-panel-200x80x3": 2,
    "plexi-vertical-400x160x3": 2,
    "plexi-vertical-760x160x3": 2,
}


def test_bom_quantities() -> None:
    rows = bom(VARIANTS["standard"])
    assert {row["part"]: row["quantity"] for row in rows} == EXPECTED_QUANTITIES
    assert sum(row["quantity"] for row in rows) == 91


def test_instances_cover_every_body_once() -> None:
    instances = build_instances(VARIANTS["standard"])
    assert len(instances) == 91
    assert Counter(inst.part_key for inst in instances) == EXPECTED_QUANTITIES
    assert len({inst.name for inst in instances}) == 91
    assert all(len(inst.body.solids()) == 1 for inst in instances)


def test_unique_parts() -> None:
    parts = build_parts(VARIANTS["standard"])
    assert set(parts) == set(EXPECTED_QUANTITIES)
    assert all(len(part.solids()) == 1 and part.is_valid for part in parts.values())


def test_assembly_envelope_and_volume() -> None:
    assembly = build_assembly(VARIANTS["standard"])
    solids = assembly.solids()
    assert len(solids) == 91
    bb = assembly.bounding_box()
    assert bb.min.X == pytest.approx(-580.7291, abs=1e-3)
    assert bb.min.Y == pytest.approx(0.0, abs=1e-3)
    assert bb.min.Z == pytest.approx(0.0, abs=1e-3)
    assert bb.max.X == pytest.approx(1160.7291, abs=1e-3)
    assert bb.max.Y == pytest.approx(1530.0, abs=1e-3)
    assert bb.max.Z == pytest.approx(1210.0, abs=1e-3)
    assert (bb.size.X, bb.size.Y, bb.size.Z) == pytest.approx(
        (1741.4582, 1530.0, 1210.0), abs=1e-2
    )

    total = sum(solid.volume for solid in solids)
    assert total == pytest.approx(36076228.0363, rel=1e-6)
