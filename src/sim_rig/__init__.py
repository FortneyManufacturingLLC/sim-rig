# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Fortney Sim Rig parametric CAD."""
from .model import (
    DEFAULT_VARIANT,
    RigInstance,
    bom,
    build_assembly,
    build_instances,
    build_parts,
)
from .params import (
    PROFILES,
    VARIANTS,
    MonitorStandParams,
    PlexiPanelParams,
    RigParams,
    SecondPedalDeckParams,
    UpperLayerParams,
    UprightPairParams,
    WheelMountParams,
)
from .plates import build_plexi_panel, build_plexi_sheet, build_side_plate, build_top_plate
from .profiles import (
    extrude_profile,
    profile_4040,
    profile_4080,
    profile_40120,
    section_face,
)
from .superstructure import (
    build_monitor_bracket_h,
    build_monitor_bracket_v,
    build_monitor_clamp_bolt,
    build_monitor_clamp_plate,
    build_monitor_pivot_bolt,
    build_vesa_plate,
    build_wheel_mount_bracket,
    build_wheel_mount_plate,
)

__all__ = [
    "DEFAULT_VARIANT",
    "PROFILES",
    "VARIANTS",
    "MonitorStandParams",
    "PlexiPanelParams",
    "RigInstance",
    "RigParams",
    "SecondPedalDeckParams",
    "UpperLayerParams",
    "UprightPairParams",
    "WheelMountParams",
    "bom",
    "build_assembly",
    "build_instances",
    "build_parts",
    "build_monitor_bracket_h",
    "build_monitor_bracket_v",
    "build_monitor_clamp_bolt",
    "build_monitor_clamp_plate",
    "build_monitor_pivot_bolt",
    "build_plexi_panel",
    "build_plexi_sheet",
    "build_side_plate",
    "build_top_plate",
    "build_vesa_plate",
    "build_wheel_mount_bracket",
    "build_wheel_mount_plate",
    "extrude_profile",
    "profile_4040",
    "profile_4080",
    "profile_40120",
    "section_face",
]
