# SPDX-License-Identifier: CERN-OHL-S-2.0
"""LG UltraGear 27GP83B-B open reference CAD (build123d), panel head only.

The monitor as it hangs on a VESA 100 x 100 bracket after the stand has been
unclipped: no stand, no quick-release carriage, VESA holes flush in the back
plane at z = 51.7 mm.

Quick start::

    from lg_27gp83b import (
        SPEC, build_assembly, build_instances, build_unique_parts,
        check_lg_27gp83b, envelopes,
    )

    head = build_assembly()               # 614.2 x 364.8 x 51.7 mm, 4 solids
    env = envelopes()                    # overall, screen, disc, VESA, bay boxes
    report = check_lg_27gp83b()          # published-spec checks
    parts = build_unique_parts()          # 4 unique part designs
"""
from .body import (
    HEAD_NODES,
    NODE_PART_KEY,
    build_accent_ring,
    build_emblem,
    build_head_assembly,
    build_head_instances,
    build_screen,
    build_shell,
)
from .fit import FitCheck, FitReport, check_lg_27gp83b, envelopes
from .model import (
    NODES,
    NODE_ORDER,
    PART_NAMES,
    bom,
    bom_from_instances,
    build_assembly,
    build_instances,
    build_unique_parts,
    part_display_name,
)
from .params import SPEC, MonitorSpec

__all__ = [
    "HEAD_NODES",
    "NODE_PART_KEY",
    "NODES",
    "NODE_ORDER",
    "PART_NAMES",
    "SPEC",
    "FitCheck",
    "FitReport",
    "MonitorSpec",
    "bom",
    "bom_from_instances",
    "build_accent_ring",
    "build_assembly",
    "build_emblem",
    "build_head_assembly",
    "build_head_instances",
    "build_instances",
    "build_screen",
    "build_shell",
    "build_unique_parts",
    "check_lg_27gp83b",
    "envelopes",
    "part_display_name",
]
