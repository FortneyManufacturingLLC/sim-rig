# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the Fractal Design Torrent model.

The Torrent is a reference model: the product repositories that design around
it (for example a PC rack structure) consume its envelope, clearance zones
(:mod:`fractal_torrent.fit`) and STEP parts from here.
"""
from __future__ import annotations

from build123d import Compound

from .case import build_case_assembly, build_case_instances
from .geom import AssemblyInstance
from .params import TORRENT, TorrentSpec

#: Viewer / export node order of the Torrent (one layer per node).
CASE_NODES: tuple[str, ...] = (
    "left_panel",
    "right_panel",
    "chassis",
    "front_grille",
    "feet",
    "front_fans",
    "bottom_fans",
    "mounts_filters",
    "motherboard",
    "psu",
    "drives",
    "details",
)
NODE_ORDER: tuple[str, ...] = CASE_NODES

PART_NAMES: dict[str, str] = {
    "side-panel": "Torrent steel side panel (1.2 mm, Black Solid)",
    "glass-panel": "Torrent tempered glass side panel (4 mm, TG versions)",
    "top-lid": "Torrent top lid with front I/O opening",
    "bottom-panel": "Torrent bottom panel with intake opening",
    "front-chassis-frame": "Torrent front chassis frame ring",
    "rear-panel": "Torrent rear panel with fan / I/O / slot / PSU cut-outs",
    "motherboard-tray": "Torrent motherboard tray with cable grommets",
    "front-grille": "Torrent front grille: frame ring + 11 slats",
    "badge": "Fractal front badge plate",
    "io-module": "Top-front I/O module (power, reset, 2x USB-A, USB-C, audio, mic)",
    "foot": "Torrent tapered foot",
    "fan-180x38": "180 x 38 mm front fan blockout (Dynamic X2 GP-18)",
    "fan-140x25": "140 x 25 mm bottom fan blockout (Dynamic X2 GP-14)",
    "bottom-fan-bracket": "Bottom fan bracket (3 x 136 mm openings)",
    "bottom-dust-filter": "Bottom dust filter",
    "front-filter": "Front mesh filter",
    "rear-fan-mount": "Rear 140 mm fan mounting ring (empty mount)",
    "motherboard-assembly": "ATX motherboard + standoffs reference blockout",
    "psu-blockout": "ATX PSU bay blockout (150 x 86 x 230 mm)",
    "drive-35-blockout": "3.5-inch drive blockout on tray cable side",
}

#: Friendlier BOM group names where the viewer splits a part across nodes.
_BOM_GROUP: dict[str, str] = {"left_panel": "side_panels", "right_panel": "side_panels"}


def part_display_name(part_key: str) -> str:
    """Human name for a BOM part key."""
    return PART_NAMES.get(part_key, part_key)


def build_instances(spec: TorrentSpec = TORRENT) -> list[AssemblyInstance]:
    """Every Torrent body in the case frame, grouped by viewer/export node."""
    return build_case_instances(spec)


def build_assembly(spec: TorrentSpec = TORRENT) -> Compound:
    """The complete Torrent reference model as one compound (case frame)."""
    return build_case_assembly(spec)


def build_unique_parts(spec: TorrentSpec = TORRENT) -> dict[str, object]:
    """One representative body per unique part key, in the case frame."""
    parts: dict[str, object] = {}
    for inst in build_case_instances(spec):
        parts.setdefault(inst.part_key, inst.body)
    return parts


def bom_from_instances(instances: list[AssemblyInstance]) -> list[dict]:
    """Bill of materials aggregated by part key from placed instances."""
    rows: dict[str, dict] = {}
    for inst in sorted(instances, key=lambda i: (i.part_key, i.group)):
        group = _BOM_GROUP.get(inst.group, inst.group)
        row = rows.get(inst.part_key)
        if row is None:
            rows[inst.part_key] = {
                "part_key": inst.part_key,
                "name": part_display_name(inst.part_key),
                "group": group,
                "qty": 1,
            }
        else:
            row["qty"] += 1
    return [rows[key] for key in sorted(rows)]


def bom(spec: TorrentSpec = TORRENT) -> list[dict]:
    """Full BOM of the Torrent reference model."""
    return bom_from_instances(build_case_instances(spec))


__all__ = [
    "CASE_NODES",
    "NODE_ORDER",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_instances",
    "build_unique_parts",
    "part_display_name",
]
