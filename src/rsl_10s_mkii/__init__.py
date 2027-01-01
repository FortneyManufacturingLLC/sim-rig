# SPDX-License-Identifier: CERN-OHL-S-2.0
"""RSL Speedwoofer 10S MKII open reference CAD (build123d).

Quick start::

    from rsl_10s_mkii import (
        NODES, SPEC, VARIANTS, build_assembly, build_instances,
        build_unique_parts, check_rsl, clearance_zones, envelopes,
    )

    sub = build_assembly()                    # grille off, 381 x 441.45 x 393.7 mm overall
    sub_grille = build_assembly(include_grille=True)  # 447.45 mm deep overall
    parts = build_unique_parts()              # 45 unique part designs
    zones = clearance_zones()                 # envelopes + 5 in rear wall clearance
    report = check_rsl()                      # 13 published-spec checks, all pass
"""
from .fit import FitCheck, FitReport, check_rsl, clearance_zones, envelopes
from .model import (
    BASE_NODES,
    NODES,
    NODE_ORDER,
    NODE_PART_KEY,
    NODE_PART_KEYS,
    PART_NAMES,
    bom,
    bom_from_instances,
    build_assembly,
    build_instances,
    build_unique_parts,
    part_display_name,
)
from .params import DEFAULT_FINISH, SPEC, VARIANTS, FinishSpec, SpeedwooferSpec

__all__ = [
    "BASE_NODES",
    "DEFAULT_FINISH",
    "NODES",
    "NODE_ORDER",
    "NODE_PART_KEY",
    "NODE_PART_KEYS",
    "PART_NAMES",
    "SPEC",
    "VARIANTS",
    "FinishSpec",
    "FitCheck",
    "FitReport",
    "SpeedwooferSpec",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_instances",
    "build_unique_parts",
    "check_rsl",
    "clearance_zones",
    "envelopes",
    "part_display_name",
]
