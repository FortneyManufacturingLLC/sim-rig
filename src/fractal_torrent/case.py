# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Parametric build123d reference model of the Fractal Design Torrent.

The model is built in the case frame of :mod:`fractal_torrent.params`:

* **X** 0..242 mm - across the case (left = 0, right = 242, looking at the front)
* **Y** 0..544 mm - depth (front grille face = 0, rear panel = 544)
* **Z** 0..530 mm - height above the floor (feet underside = 0, top lid = 530)

It reproduces the published outer envelope (544 x 242 x 530 mm overall;
525 x 242 x 495 mm without feet / front protrusion), the visible feature
layout (front slatted grille, top I/O, feet, side panels, rear cut-outs) and
the main internal volumes: motherboard tray and ATX board, PSU bay, drive
bays, the two 180 x 38 mm front fans, the three 140 x 25 mm bottom fans and
the 140 mm rear fan mount. Interior positions are measured from Fractal's
user-guide drawings; hard-to-see details are blockouts (see
``docs/PRODUCT_RESEARCH.md``).

Every builder returns parts in the case frame; :func:`build_case_instances`
assembles them into named, grouped instances for export and the viewer.
"""
from __future__ import annotations

from build123d import Align, Circle, Compound, Cylinder, Pos

from .fans import build_axial_fan, fan_hole_spacing_mm
from .geom import (
    XY_TO_Z,
    XZ_TO_NEG_Y,
    YZ_TO_X,
    AssemblyInstance,
    box,
    circle,
    place,
    polygon,
    rrect,
    slab,
)
from .params import TORRENT, TorrentSpec

# Front grille outline (X, Z) and the opening it frames: chamfered top corners
# and raked bottom corners, traced from Fractal's product render.
FRONT_OUTER_MM = (
    (0.0, 30.0),
    (14.0, 16.0),
    (228.0, 16.0),
    (242.0, 30.0),
    (242.0, 502.0),
    (214.0, 530.0),
    (28.0, 530.0),
    (0.0, 502.0),
)
FRONT_OPENING_MM = (
    (12.0, 40.0),
    (22.0, 30.0),
    (220.0, 30.0),
    (230.0, 40.0),
    (230.0, 498.0),
    (210.0, 518.0),
    (32.0, 518.0),
    (12.0, 498.0),
)
GRILLE_BARS = 11
GRILLE_SLOT_MM = 11.0
GRILLE_DEPTH_MM = 10.0
GRILLE_RECESS_MM = 3.0
FRONT_FILTER_MM = 0.8
BADGE_MM = (44.0, 98.0, 104.0, 122.0)  # x0, x1, z0, z1 on the front face

# 3.5-inch drive blockouts on the cable side of the motherboard tray.
DRIVE_X_MM = (211.0, 237.0)
DRIVE_Y_MM = (250.0, 352.0)
DRIVE_Z_MM = ((66.0, 212.0), (226.0, 372.0))


# ---------------------------------------------------------------------------
# Enclosure: panels, lid, rear wall, chassis frame and motherboard tray
# ---------------------------------------------------------------------------


def build_side_panel(s: TorrentSpec = TORRENT, right: bool = False):
    """One side panel (left by default): 1.2 mm steel or 4 mm tempered glass.

    The panel material comes from ``TorrentSpec.left_panel_material`` /
    ``right_panel_material`` (``"steel"`` for the Solid case, ``"glass"`` for
    the TG versions). Glass panels are thicker (4 mm) and start 3 mm further
    back (Y 24) so they clear the front chassis frame; their outer face stays
    flush with the 242 mm overall width.
    """
    glass = s.panel_material(right) == "glass"
    t = s.panel_thickness_mm(right)
    x0 = (s.width_mm - t) if right else 0.0
    z0 = s.feet_height_mm + 5.0
    z1 = s.height_mm - 6.0
    if glass:
        face = rrect(24.0, s.depth_mm - 4.0, z0, z1, 8.0)
    else:
        face = rrect(21.0, s.depth_mm - 4.0, z0, z1, 10.0)
    return slab(face, YZ_TO_X, (x0, 0.0, 0.0), t)


def build_top_lid(s: TorrentSpec = TORRENT):
    """Top lid with the recessed front I/O opening."""
    face = rrect(0.0, s.width_mm, s.front_grille_mm, s.depth_mm, 9.0)
    face -= rrect(*_io_rect(s), 4.5)
    return slab(face, XY_TO_Z, (0.0, 0.0, s.height_mm - s.top_panel_mm), s.top_panel_mm)


def build_bottom_panel(s: TorrentSpec = TORRENT):
    """Bottom panel with the large bottom-intake opening under the fans."""
    fx0, fx1 = s.bottom_fan_span_x_mm
    fy0, fy1 = s.bottom_fan_span_y_mm
    face = rrect(0.0, s.width_mm, s.front_grille_mm, s.depth_mm, 8.0)
    face -= rrect(fx0 - 10.0, fx1 + 10.0, fy0 - 13.0, fy1 + 5.0, 14.0)
    return slab(face, XY_TO_Z, (0.0, 0.0, s.feet_height_mm), s.bottom_panel_mm)


def build_front_chassis_frame(s: TorrentSpec = TORRENT):
    """Front steel frame ring just behind the grille (air intake opening)."""
    face = rrect(2.0, s.width_mm - 2.0, s.feet_height_mm, s.height_mm, 6.0)
    face -= rrect(18.0, s.width_mm - 18.0, s.feet_height_mm + 19.0, s.height_mm - 18.0, 14.0)
    return slab(face, XZ_TO_NEG_Y, (0.0, s.front_grille_mm + 4.0, 0.0), 4.0)


def build_rear_panel(s: TorrentSpec = TORRENT):
    """Rear wall with the fan, I/O shield, expansion-slot and PSU openings."""
    face = rrect(0.0, s.width_mm, s.feet_height_mm, s.height_mm, 10.0)
    fx, fz = s.rear_fan_center_mm
    face -= circle(fx, fz, s.rear_fan_size_mm - 6.0)
    # motherboard I/O shield cut-out (44.45 x 158.75 mm, standing vertically)
    face -= rrect(156.0, 202.0, 285.5, 433.5, 3.0)
    # seven horizontal expansion-slot openings on a 20.32 mm pitch
    for zc in s.expansion_slot_zs_mm:
        face -= rrect(52.0, 188.0, zc - 5.75, zc + 5.75, 2.5)
    # PSU opening at the top rear
    (px0, px1), _, (pz0, pz1) = s.psu_box_mm
    face -= rrect(px0 + 13.0, px1 - 13.0, pz0 + 4.0, pz1 - 4.0, 3.0)
    return slab(face, XZ_TO_NEG_Y, (0.0, s.depth_mm, 0.0), s.rear_panel_mm)


def build_motherboard_tray(s: TorrentSpec = TORRENT):
    """Motherboard tray with CPU backplate cut-out and cable grommets."""
    face = rrect(
        238.0, s.depth_mm - s.rear_panel_mm, s.feet_height_mm + 1.5, s.height_mm - 5.0, 10.0
    )
    cy, cz = s.cpu_center_yz_mm
    face -= rrect(cy - 58.0, cy + 58.0, cz - 58.0, cz + 58.0, 16.0)
    for z0, z1 in ((110.0, 165.0), (235.0, 290.0), (360.0, 415.0)):
        face -= rrect(250.0, 274.0, z0, z1, 9.0)
    face -= rrect(330.0, 470.0, 498.0, 521.0, 8.0)
    return slab(face, YZ_TO_X, (s.tray_x_mm, 0.0, 0.0), s.tray_mm)


# ---------------------------------------------------------------------------
# Front grille, feet, badge, top I/O
# ---------------------------------------------------------------------------


def _front_opening_face():
    return polygon(list(FRONT_OPENING_MM))


def build_front_grille(s: TorrentSpec = TORRENT) -> Compound:
    """Front fascia: chamfered frame ring plus 11 vertical grille slats."""
    outer = polygon(list(FRONT_OUTER_MM))
    opening = _front_opening_face()
    depth = s.front_grille_mm
    frame = slab(outer - opening, XZ_TO_NEG_Y, (0.0, depth, 0.0), depth)

    # slatted insert, recessed 3 mm behind the frame face
    bars = slab(opening, XZ_TO_NEG_Y, (0.0, depth - GRILLE_RECESS_MM, 0.0), GRILLE_DEPTH_MM)
    x_left = min(p[0] for p in FRONT_OPENING_MM)
    x_right = max(p[0] for p in FRONT_OPENING_MM)
    bar_w = (x_right - x_left - (GRILLE_BARS - 1) * GRILLE_SLOT_MM) / GRILLE_BARS
    for i in range(GRILLE_BARS - 1):
        xs = x_left + (i + 1) * bar_w + i * GRILLE_SLOT_MM
        slot = rrect(xs, xs + GRILLE_SLOT_MM, 12.0, s.height_mm - 12.0, 2.5)
        bars -= slab(slot, XZ_TO_NEG_Y, (0.0, depth + 1.0, 0.0), depth + 2.0)

    return Compound(children=[frame, bars], label="front-grille")


def build_badge(s: TorrentSpec = TORRENT):
    """Brushed Fractal badge plate on the lower-left grille slats."""
    return box(BADGE_MM[0], BADGE_MM[1], 0.0, 3.0, BADGE_MM[2], BADGE_MM[3])


def build_foot(s: TorrentSpec = TORRENT, rear: bool = False):
    """One tapered foot prism (front by default), Z 0..35, spanning X 12..58."""
    front_pts = [
        (20.0, 35.0),
        (78.0, 35.0),
        (86.0, 14.0),
        (76.0, 0.0),
        (30.0, 0.0),
        (20.0, 14.0),
    ]
    d = s.depth_mm
    pts = [(d - p[0], p[1]) for p in front_pts] if rear else front_pts
    return slab(polygon(pts), YZ_TO_X, (12.0, 0.0, 0.0), 46.0)


def _io_rect(s: TorrentSpec) -> tuple[float, float, float, float]:
    return (52.0, 190.0, 26.0, 52.0)


def build_io_module(s: TorrentSpec = TORRENT) -> Compound:
    """Top-front I/O panel: bezel plate with flush power/reset buttons and ports."""
    x0, x1, y0, y1 = _io_rect(s)
    top = s.height_mm
    parts = []
    # bezel plate, its top face 1.5 mm below the lid surface
    plate = slab(
        rrect(x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4, 4.5),
        XY_TO_Z,
        (0.0, 0.0, top - 4.5),
        3.0,
    )
    parts.append(plate)
    yc = (y0 + y1) / 2.0

    def insert(face, x_centre: float):
        """Button/port insert: flush with the lid top (Z = 530)."""
        return slab(Pos(x_centre, yc) * face, XY_TO_Z, (0.0, 0.0, top - 3.0), 3.0)

    parts.append(insert(Circle(5.5), 64.0))  # power button
    parts.append(insert(Circle(2.0), 81.0))  # reset button
    parts.append(insert(rrect(-6.5, 6.5, -2.75, 2.75, 1.0), 98.0))  # USB-A 1
    parts.append(insert(rrect(-6.5, 6.5, -2.75, 2.75, 1.0), 116.0))  # USB-A 2
    parts.append(insert(rrect(-4.5, 4.5, -1.9, 1.9, 1.5), 133.0))  # USB-C 20 Gbps
    parts.append(insert(Circle(1.9), 148.0))  # audio jack
    parts.append(insert(Circle(1.9), 158.0))  # microphone jack
    return Compound(children=parts, label="io-module")


# ---------------------------------------------------------------------------
# Fans, mounts, filters
# ---------------------------------------------------------------------------


def build_front_fans(s: TorrentSpec = TORRENT) -> list:
    """The two installed 180 x 38 mm front fans, placed in the case frame."""
    fan = build_axial_fan(s.front_fan_size_mm, s.front_fan_thickness_mm)
    # local +Z (airflow) -> world +Y (into the case); local +Y -> world -Z
    frame = ((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0))
    return [
        place(fan, (s.centre_x_mm, s.front_fan_y_mm, zc), *frame)
        for zc in s.front_fan_z_centers_mm
    ]


def build_bottom_fans(s: TorrentSpec = TORRENT) -> list:
    """The three installed 140 x 25 mm bottom fans, placed in the case frame."""
    fan = build_axial_fan(s.bottom_fan_size_mm, s.bottom_fan_thickness_mm)
    frame = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    return [
        place(fan, (s.centre_x_mm, yc, s.bottom_fan_z_mm), *frame)
        for yc in s.bottom_fan_y_centers_mm
    ]


def build_bottom_fan_bracket(s: TorrentSpec = TORRENT):
    """3 mm bottom fan bracket with three 136 mm openings for the 140 mm fans."""
    face = rrect(43.0, 199.0, 58.0, 510.0, 10.0)
    for yc in s.bottom_fan_y_centers_mm:
        face -= circle(s.centre_x_mm, yc, 136.0)
    z0 = s.feet_height_mm + s.bottom_panel_mm
    return slab(face, XY_TO_Z, (0.0, 0.0, z0), 3.0)


def build_bottom_dust_filter(s: TorrentSpec = TORRENT):
    """Thin bottom dust filter under the intake opening (inside the feet)."""
    return box(41.0, 201.0, 56.0, 504.0, s.feet_height_mm - 1.5, s.feet_height_mm)


def build_front_filter(s: TorrentSpec = TORRENT):
    """Front mesh filter just behind the grille slats (Y 13.0..13.8)."""
    back_y = GRILLE_RECESS_MM + GRILLE_DEPTH_MM + FRONT_FILTER_MM
    return slab(_front_opening_face(), XZ_TO_NEG_Y, (0.0, back_y, 0.0), FRONT_FILTER_MM)


def build_rear_fan_mount(s: TorrentSpec = TORRENT):
    """Empty 140 mm rear fan mounting ring (no rear fan ships with the case)."""
    fx, fz = s.rear_fan_center_mm
    face = rrect(fx - 70.0, fx + 70.0, fz - 70.0, fz + 70.0, 8.0)
    face -= circle(fx, fz, s.rear_fan_size_mm - 8.0)
    half = fan_hole_spacing_mm(s.rear_fan_size_mm) / 2.0
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            face -= circle(fx + sx * half, fz + sz * half, 4.6)
    return slab(face, XZ_TO_NEG_Y, (0.0, s.depth_mm - s.rear_panel_mm, 0.0), 2.0)


# ---------------------------------------------------------------------------
# Motherboard, PSU bay, drives
# ---------------------------------------------------------------------------


def build_motherboard(s: TorrentSpec = TORRENT) -> Compound:
    """ATX reference motherboard on standoffs plus the tray standoffs."""
    px0, px1 = s.pcb_x_mm  # chamber face, rear face against the standoffs
    cy, cz = s.cpu_center_yz_mm
    parts = []

    pcb = slab(
        rrect(s.mobo_y0_mm, s.mobo_y1_mm, s.mobo_z0_mm, s.mobo_z1_mm, 5.0),
        YZ_TO_X,
        (px0, 0.0, 0.0),
        px1 - px0,
    )
    parts.append(pcb)

    def face_block(y0, y1, z0, z1, x0, radius=1.0):
        """Block standing on the PCB surface at X = px0, from x0 out to px0."""
        return slab(rrect(y0, y1, z0, z1, radius), YZ_TO_X, (x0, 0.0, 0.0), px0 - x0)

    # CPU socket frame
    parts.append(face_block(cy - 30.0, cy + 30.0, cz - 30.0, cz + 30.0, px0 - 4.5, 4.0))
    # four DIMM slots between the socket and the front edge of the board
    for i in range(4):
        y0 = 372.0 + i * 7.5
        parts.append(face_block(y0, y0 + 5.5, 272.0, 404.0, px0 - 6.0, 1.2))
    # PCIe slots (x16 cards at the top, middle and bottom of the stack)
    for zc in s.expansion_slot_zs_mm:
        if zc in (300.0, 259.36, 178.08):
            parts.append(face_block(335.0, 435.0, zc - 4.0, zc + 4.0, px0 - 4.0, 1.2))
    # chipset heatsink and VRM heatsinks
    parts.append(face_block(288.0, 338.0, 168.0, 212.0, px0 - 14.0, 3.0))
    parts.append(face_block(494.0, 505.0, 286.0, 426.0, px0 - 12.0, 1.5))
    parts.append(face_block(440.0, 494.0, 421.0, 431.0, px0 - 11.0, 1.5))

    # six standoffs between the PCB rear face and the motherboard tray.
    # Placed with an exact axis-permutation frame (local +Z -> world +X) rather
    # than a 90 degree rotation so the exported STEP bytes are identical on
    # Windows and Linux (no sin/cos residue in the circle control points).
    standoff_len = s.pcb_standoff_mm
    standoff = Cylinder(
        3.0, standoff_len, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    for y, z in (
        (275.0, 145.0),
        (495.0, 145.0),
        (275.0, 420.0),
        (495.0, 420.0),
        (380.0, 145.0),
        (380.0, 420.0),
    ):
        parts.append(
            place(standoff, (px1, y, z), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
        )
    return Compound(children=parts, label="motherboard-assembly")


def build_psu_blockout(s: TorrentSpec = TORRENT):
    """ATX PSU blockout in the top-rear bay (150 x 86 x 230 mm, max length)."""
    (x0, x1), (y0, y1), (z0, z1) = s.psu_box_mm
    return box(x0, x1, y0, y1, z0, z1)


def build_drive_35(s: TorrentSpec = TORRENT, index: int = 0):
    """3.5-inch drive blockout on the cable side of the motherboard tray."""
    z0, z1 = DRIVE_Z_MM[index % len(DRIVE_Z_MM)]
    face = rrect(DRIVE_Y_MM[0], DRIVE_Y_MM[1], z0, z1, 4.0)
    return slab(face, YZ_TO_X, (DRIVE_X_MM[0], 0.0, 0.0), DRIVE_X_MM[1] - DRIVE_X_MM[0])


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def build_chassis_parts(s: TorrentSpec = TORRENT) -> dict[str, object]:
    """The fixed enclosure parts (without the two removable side panels)."""
    return {
        "top-lid": build_top_lid(s),
        "bottom-panel": build_bottom_panel(s),
        "front-chassis-frame": build_front_chassis_frame(s),
        "rear-panel": build_rear_panel(s),
        "motherboard-tray": build_motherboard_tray(s),
    }


def build_case_instances(s: TorrentSpec = TORRENT) -> list[AssemblyInstance]:
    """Every part of the Torrent reference model, grouped for export/viewer."""
    out: list[AssemblyInstance] = []

    # side panels (separate nodes so the viewer can open either side; steel
    # "side-panel" or tempered glass "glass-panel" depending on the variant)
    left_key = "glass-panel" if s.panel_material(right=False) == "glass" else "side-panel"
    right_key = "glass-panel" if s.panel_material(right=True) == "glass" else "side-panel"
    out.append(AssemblyInstance("side-panel-left", left_key, "left_panel", build_side_panel(s)))
    out.append(
        AssemblyInstance(
            "side-panel-right", right_key, "right_panel", build_side_panel(s, right=True)
        )
    )

    # chassis shell
    for key, body in build_chassis_parts(s).items():
        out.append(AssemblyInstance(f"chassis-{key}", key, "chassis", body))

    # front grille, badge and top I/O
    out.append(AssemblyInstance("front-grille", "front-grille", "front_grille", build_front_grille(s)))
    out.append(AssemblyInstance("badge", "badge", "details", build_badge(s)))
    out.append(AssemblyInstance("io-module", "io-module", "details", build_io_module(s)))

    # feet: front-left, front-right, rear-left, rear-right (mirrored shape pair)
    out.append(AssemblyInstance("foot-front-left", "foot", "feet", build_foot(s, rear=False)))
    out.append(
        AssemblyInstance("foot-front-right", "foot", "feet", Pos(184.0, 0.0, 0.0) * build_foot(s, rear=False))
    )
    out.append(AssemblyInstance("foot-rear-left", "foot", "feet", build_foot(s, rear=True)))
    out.append(
        AssemblyInstance("foot-rear-right", "foot", "feet", Pos(184.0, 0.0, 0.0) * build_foot(s, rear=True))
    )

    # installed fans
    for i, body in enumerate(build_front_fans(s)):
        out.append(AssemblyInstance(f"front-fan-{i + 1}", "fan-180x38", "front_fans", body))
    for i, body in enumerate(build_bottom_fans(s)):
        out.append(AssemblyInstance(f"bottom-fan-{i + 1}", "fan-140x25", "bottom_fans", body))

    # mounts and filters
    out.append(AssemblyInstance("bottom-fan-bracket", "bottom-fan-bracket", "mounts_filters", build_bottom_fan_bracket(s)))
    out.append(AssemblyInstance("bottom-dust-filter", "bottom-dust-filter", "mounts_filters", build_bottom_dust_filter(s)))
    out.append(AssemblyInstance("front-filter", "front-filter", "mounts_filters", build_front_filter(s)))
    out.append(AssemblyInstance("rear-fan-mount", "rear-fan-mount", "mounts_filters", build_rear_fan_mount(s)))

    # hardware blockouts
    out.append(AssemblyInstance("motherboard", "motherboard-assembly", "motherboard", build_motherboard(s)))
    out.append(AssemblyInstance("psu", "psu-blockout", "psu", build_psu_blockout(s)))
    for i in range(len(DRIVE_Z_MM)):
        out.append(AssemblyInstance(f"drive-35-{i + 1}", "drive-35-blockout", "drives", build_drive_35(s, i)))
    return out


def build_case_assembly(s: TorrentSpec = TORRENT) -> Compound:
    """The complete Torrent reference model as one compound (case frame)."""
    instances = build_case_instances(s)
    return Compound(children=[inst.body for inst in instances], label="fractal-design-torrent")


__all__ = [
    "build_case_assembly",
    "build_case_instances",
    "build_chassis_parts",
    "build_front_grille",
    "build_side_panel",
]
