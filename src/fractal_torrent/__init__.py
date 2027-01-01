# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Fractal Design Torrent open reference CAD (build123d).

Quick start::

    from fractal_torrent import (
        CASE_ENVELOPES, TORRENT, VARIANTS, build_assembly, build_case_instances,
        build_unique_parts, check_torrent, clearance_zones,
    )

    case = build_assembly()                 # Solid: 544 x 242 x 530 mm, 122 solids
    tg = build_assembly(VARIANTS["tg"])     # TG: 4 mm tempered glass both sides
"""
from .case import build_case_assembly, build_case_instances
from .fit import (
    FitCheck,
    FitReport,
    check_torrent,
    clearance_zones,
    envelopes,
)
from .model import (
    CASE_NODES,
    NODE_ORDER,
    bom,
    bom_from_instances,
    build_assembly,
    build_unique_parts,
    part_display_name,
)
from .params import (
    CASE_ENVELOPES,
    PANEL_MATERIALS,
    TORRENT,
    VARIANTS,
    CaseEnvelope,
    TorrentSpec,
    with_glass,
)

__all__ = [
    "CASE_ENVELOPES",
    "CASE_NODES",
    "NODE_ORDER",
    "PANEL_MATERIALS",
    "TORRENT",
    "VARIANTS",
    "CaseEnvelope",
    "FitCheck",
    "FitReport",
    "TorrentSpec",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_case_assembly",
    "build_case_instances",
    "build_unique_parts",
    "check_torrent",
    "clearance_zones",
    "envelopes",
    "part_display_name",
    "with_glass",
]
