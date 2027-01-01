# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the LG UltraGear 27GP83B-B reference model.

The model is a reference for rig / mount design: the outer envelope and the
VESA 100 x 100 pattern are LG's published numbers; the rear disc, accents and
I/O bay are reconstructed from LG's official product renders.
"""
from __future__ import annotations

from build123d import Compound

from .body import HEAD_NODES, NODE_PART_KEY, build_head_assembly, build_head_instances
from .geom import AssemblyInstance
from .params import SPEC, MonitorSpec

#: Viewer / export node order (one layer per node).
NODES: tuple[str, ...] = HEAD_NODES
NODE_ORDER: tuple[str, ...] = NODES

PART_NAMES: dict[str, str] = {
    "shell": "27GP83B-B shell: front slab, round rear disc, knurl, VESA 100x100, I/O bay",
    "screen": "27GP83B-B active screen glass (597.7 x 336.2 mm, 27 in 16:9)",
    "accent-ring": "Red accent ring, flush in the back plane (o310-326 mm)",
    "emblem": "Red emblem bars on the upper rear disc, flush in the back plane",
}


def part_display_name(part_key: str) -> str:
    """Human name for a BOM part key."""
    return PART_NAMES.get(part_key, part_key)


def build_instances(spec: MonitorSpec = SPEC) -> list[AssemblyInstance]:
    """Every panel-head body in the model frame, grouped by viewer/export node."""
    return build_head_instances(spec)


def build_assembly(spec: MonitorSpec = SPEC) -> Compound:
    """The complete panel-head reference model as one compound (model frame)."""
    return build_head_assembly(spec)


def build_unique_parts(spec: MonitorSpec = SPEC) -> dict[str, object]:
    """One representative body per unique part key."""
    parts: dict[str, object] = {}
    for inst in build_head_instances(spec):
        parts.setdefault(inst.part_key, inst.body)
    return parts


def bom_from_instances(instances: list[AssemblyInstance]) -> list[dict]:
    """Bill of materials aggregated by part key from placed instances."""
    rows: dict[str, dict] = {}
    for inst in sorted(instances, key=lambda i: (i.part_key, i.group)):
        row = rows.get(inst.part_key)
        if row is None:
            rows[inst.part_key] = {
                "part_key": inst.part_key,
                "name": part_display_name(inst.part_key),
                "group": inst.group,
                "qty": 1,
            }
        else:
            row["qty"] += 1
    return [rows[key] for key in sorted(rows)]


def bom(spec: MonitorSpec = SPEC) -> list[dict]:
    """Full BOM of the 27GP83B-B reference model."""
    return bom_from_instances(build_head_instances(spec))


__all__ = [
    "NODES",
    "NODE_ORDER",
    "NODE_PART_KEY",
    "PART_NAMES",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_instances",
    "build_unique_parts",
    "part_display_name",
]
