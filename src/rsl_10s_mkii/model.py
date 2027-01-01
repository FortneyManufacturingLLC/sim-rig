# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Assembly, unique-part and BOM views of the RSL Speedwoofer 10S MKII model."""
from __future__ import annotations

from build123d import Compound

from . import body
from .body import BASE_NODES, NODES, NODE_PART_KEY, build_instances as _build_instances
from .geom import AssemblyInstance
from .params import SPEC, SpeedwooferSpec

NODE_ORDER: tuple[str, ...] = NODES

#: Human names for every BOM part key.
PART_NAMES: dict[str, str] = {
    "cabinet-shell": "10S MKII cabinet shell: 3/4 in MDF wraparound (side/top/bottom), hollow",
    "rear-panel": "10S MKII rear panel: 3/4 in MDF, slot port and amp pocket",
    "internal-brace": "Integrated MDF cross-brace (two lightening windows)",
    "port-duct": "Rear-vented Compression Guide slot-port duct (300 x 24 mm mouth)",
    "front-baffle": "10S MKII front baffle: 1 in laminated MDF, driver cut-out",
    "baffle-plug": "Front-baffle corner screw cap (black plastic)",
    "plinth": "High-gloss lower front plinth with curved upper lip",
    "front-wordmark": "Raised RSL icon + italic 'Speedwoofer' wordmark",
    "foot": "Rubber isolator foot, 48 mm dia x 22 mm",
    "driver-frame": "10 in cast-frame woofer: mounting flange ring, 262 mm OD",
    "driver-basket": "10 in cast-frame woofer: basket tube",
    "driver-motor": "10 in woofer motor: double magnet + front/rear plates",
    "driver-surround": "10 in woofer half-roll rubber surround (227 mm OD)",
    "driver-cone": "10 in woofer cone (182 mm OD, 14.5 mm deep)",
    "driver-dustcap": "10 in woofer convex dust cap (106 mm base)",
    "driver-screw": "Driver mounting screw (8x on 247 mm bolt circle)",
    "driver-badge": "RSL badge plate on the driver flange, 6 o'clock",
    "driver-badge-mark": "Raised RSL lettering on the driver badge",
    "grille": "Removable full-baffle cloth grille, 30 mm deep hollow shell",
    "amp-plate": "XDR-400W amplifier plate, 242 x 188 mm, recessed 2.2 mm",
    "amp-screw": "Amplifier plate perimeter screw (10x)",
    "amp-knob": "Amplifier control knob: volume / crossover / phase (3x)",
    "amp-knob-mark": "White knob indicator line (3x)",
    "amp-binding-red": "Red speaker-level binding post body (2x)",
    "amp-binding-black": "Black speaker-level binding post body (2x)",
    "amp-binding-gold": "Binding post gold collar and centre contact (4x)",
    "amp-rca-white": "White RCA jack collar + dielectric (LFE IN, LINE OUT L)",
    "amp-rca-red": "Red RCA jack collar + dielectric (LINE IN R, LINE OUT R)",
    "amp-rca-gold": "RCA jack gold barrel + centre pin (4x)",
    "amp-led": "Power LED bezel + lens",
    "amp-button": "Wireless pairing button + bezel",
    "amp-lfe-switch": "LFE / Music mode slide switch (LFE MODE SELECT)",
    "amp-toggle-base": "Auto-power toggle switch base + nut",
    "amp-toggle-lever": "Auto-power toggle switch lever",
    "amp-ground-screw": "Knurled chassis ground thumbscrew",
    "amp-power-switch": "AC rocker power switch + bezel",
    "amp-power-switch-dot": "White ON indicator dot on the rocker",
    "amp-fuse-strip": "Input-voltage / fuse strip",
    "amp-fuse-drawer": "Red fuse drawer, 115/230 V selector",
    "amp-fuse-screw": "Fuse strip retaining screw",
    "amp-inlet": "IEC C14 AC power inlet, octagonal flange",
    "amp-inlet-pin": "IEC C14 pin set (3 pins)",
    "amp-print": "White amplifier-panel print: wordmark and control legends",
    "label-paper": "Rear product label: '10SMK2' paper label",
    "label-ink": "Rear product label print: title, fine print, barcode and part number",
}

#: Node -> part keys that can appear in that node (tests use this to make sure
#: every export layer is covered).
NODE_PART_KEYS: dict[str, tuple[str, ...]] = {
    "cabinet": ("cabinet-shell",),
    "rear_panel": ("rear-panel",),
    "brace": ("internal-brace",),
    "front_baffle": ("front-baffle", "baffle-plug"),
    "plinth": ("plinth",),
    "front_logo": ("front-wordmark",),
    "feet": ("foot",),
    "woofer": (
        "driver-frame", "driver-basket", "driver-motor", "driver-surround",
        "driver-cone", "driver-dustcap", "driver-screw", "driver-badge",
        "driver-badge-mark",
    ),
    "grille": ("grille",),
    "port": ("port-duct",),
    "amplifier": (
        "amp-plate", "amp-screw", "amp-knob", "amp-knob-mark", "amp-binding-red",
        "amp-binding-black", "amp-binding-gold", "amp-rca-white", "amp-rca-red",
        "amp-rca-gold", "amp-led", "amp-button", "amp-lfe-switch", "amp-toggle-base",
        "amp-toggle-lever", "amp-ground-screw", "amp-power-switch",
        "amp-power-switch-dot", "amp-fuse-strip", "amp-fuse-drawer", "amp-fuse-screw",
        "amp-inlet", "amp-inlet-pin", "amp-print",
    ),
    "rear_label": ("label-paper", "label-ink"),
}


def part_display_name(part_key: str) -> str:
    """Human name for a BOM part key."""
    return PART_NAMES.get(part_key, part_key)


def build_instances(spec: SpeedwooferSpec = SPEC, include_grille: bool = True) -> list[AssemblyInstance]:
    """All placed bodies, grouped by viewer/export node."""
    return _build_instances(spec, include_grille=include_grille)


def build_assembly(spec: SpeedwooferSpec = SPEC, include_grille: bool = False) -> Compound:
    """Complete reference model as one compound.

    The default assembly leaves the removable grille off (baffle face at
    Y = 0, driver visible).  Pass ``include_grille=True`` for the grille-on
    configuration.
    """
    insts = _build_instances(spec, include_grille=include_grille)
    label = "rsl-speedwoofer-10s-mkii" if not include_grille else "rsl-speedwoofer-10s-mkii-with-grille"
    return Compound(children=[inst.body for inst in insts], label=label)


def build_unique_parts(spec: SpeedwooferSpec = SPEC) -> dict[str, object]:
    """One representative body per unique part key (including the grille)."""
    parts: dict[str, object] = {}
    for inst in _build_instances(spec, include_grille=True):
        parts.setdefault(inst.part_key, inst.body)
    return parts


def bom_from_instances(instances: list[AssemblyInstance]) -> list[dict]:
    """Bill of materials aggregated by part key from placed instances."""
    rows: dict[str, dict] = {}
    for inst in sorted(instances, key=lambda i: (i.part_key, i.group, i.name)):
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


def bom(spec: SpeedwooferSpec = SPEC, include_grille: bool = False) -> list[dict]:
    """Bill of materials for the base (grille-off) or grille-on model."""
    return bom_from_instances(_build_instances(spec, include_grille=include_grille))


__all__ = [
    "BASE_NODES",
    "NODES",
    "NODE_ORDER",
    "NODE_PART_KEY",
    "NODE_PART_KEYS",
    "PART_NAMES",
    "bom",
    "bom_from_instances",
    "build_assembly",
    "build_instances",
    "build_unique_parts",
    "part_display_name",
]
