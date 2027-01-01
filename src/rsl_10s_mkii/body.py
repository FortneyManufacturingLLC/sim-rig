# SPDX-License-Identifier: CERN-OHL-S-2.0
"""RSL Speedwoofer 10S MKII geometry: cabinet, baffle, driver, grille and XDR-400W amp.

Model frame: +X right across the front as seen by the audience, +Y rearward
(front baffle face at Y = 0, rear panel at Y = ``depth_mm``), +Z up from the
floor.  All dimensions are millimetres and come from
:class:`rsl_10s_mkii.params.SpeedwooferSpec`.
"""
from __future__ import annotations

import math

from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cone,
    Cylinder,
    Pos,
    Rot,
    Sphere,
    ThreePointArc,
    Line,
    Torus,
    extrude,
    make_face,
)

from . import font
from .geom import (
    AssemblyInstance,
    XZ_TO_NEG_Y,
    box,
    cyl_y,
    cyl_z,
    place,
    prism_xz,
    ring_y,
    round_slab_y,
    rounded_slab_y,
    rrect,
    slab,
    try_fillet,
)
from .params import SPEC, SpeedwooferSpec

#: Viewer / export node order (one layer per node).
NODES: tuple[str, ...] = (
    "cabinet",
    "rear_panel",
    "brace",
    "front_baffle",
    "plinth",
    "front_logo",
    "feet",
    "woofer",
    "grille",
    "port",
    "amplifier",
    "rear_label",
)

#: Nodes present with the grille removed (the published-envelope assembly).
BASE_NODES: tuple[str, ...] = tuple(node for node in NODES if node != "grille")

#: Node -> part keys that can appear in it (used by tests and the BOM).
NODE_PART_KEY: dict[str, str] = {
    "cabinet": "cabinet-shell",
    "rear_panel": "rear-panel",
    "brace": "internal-brace",
    "front_baffle": "front-baffle",
    "plinth": "plinth",
    "front_logo": "front-wordmark",
    "feet": "foot",
    "woofer": "driver-frame",
    "grille": "grille",
    "port": "port-duct",
    "amplifier": "amp-plate",
    "rear_label": "label-paper",
}


# ---------------------------------------------------------------------------
# small profile helpers
# ---------------------------------------------------------------------------
def _silhouette_face(x0: float, x1: float, ztop: float, corner_r: float, curve_fn):
    """2-D face bounded by X=x0, X=x1, Z=ztop and a convex-up bottom curve.

    The face is built in a local XY sketch (u = X, v = Z): a rounded rectangle
    of the right plan size minus everything below the arc.
    """
    z_low = min(curve_fn(x0), curve_fn(x1), curve_fn((x0 + x1) / 2.0)) - 30.0
    outer = rrect(x0, x1, z_low, ztop, corner_r)
    xa, xb = x0 - 6.0, x1 + 6.0
    xm = (x0 + x1) / 2.0
    cut = make_face(
        [
            Line((xa, z_low - 20.0), (xb, z_low - 20.0)),
            Line((xb, z_low - 20.0), (xb, curve_fn(xb))),
            ThreePointArc((xb, curve_fn(xb)), (xm, curve_fn(xm)), (xa, curve_fn(xa))),
            Line((xa, curve_fn(xa)), (xa, z_low - 20.0)),
        ]
    )
    return outer - cut


def _curve_solid_y(x0, x1, ztop, corner_r, y_front, y_back, curve_fn):
    """Extrude a :func:`_silhouette_face` along Y between ``y_front`` and ``y_back``."""
    face = _silhouette_face(x0, x1, ztop, corner_r, curve_fn)
    return slab(face, XZ_TO_NEG_Y, (0.0, y_back, 0.0), y_back - y_front)


def _plinth_outline(spec: SpeedwooferSpec):
    """2-D face of the high-gloss lower front strip (XZ sketch coordinates)."""
    x0, x1 = 0.0, spec.width_mm
    z0 = spec.body_bottom_z_mm
    edge = spec.plinth_edge_z_mm
    apex = spec.plinth_apex_z_mm
    face = make_face(
        [
            Line((x0, z0), (x1, z0)),
            Line((x1, z0), (x1, edge)),
            ThreePointArc((x1, edge), ((x0 + x1) / 2.0, apex), (x0, edge)),
            Line((x0, edge), (x0, z0)),
        ]
    )
    return face


# ---------------------------------------------------------------------------
# cabinet, rear panel, brace, port
# ---------------------------------------------------------------------------
def build_cabinet(spec: SpeedwooferSpec = SPEC):
    """Hollow wraparound cabinet tube (side/top/bottom walls, open front & rear)."""
    w, d, h = spec.width_mm, spec.depth_mm, spec.height_mm
    t = spec.panel_thickness_mm
    bottom = spec.body_bottom_z_mm
    outer = box(0.0, w, spec.baffle_thickness_mm, d, bottom, h)
    # Round the four long exterior edges (front and rear ends are covered by
    # the baffle and the flush rear panel respectively).
    y_edges = outer.edges().filter_by(Axis.Y)
    outer = try_fillet(outer, y_edges, spec.cabinet_corner_radius_mm)
    cavity = box(
        t, w - t,
        spec.baffle_thickness_mm - 1.0, d + 1.0,
        bottom + t, h - t,
    )
    return outer - cavity


def build_rear_panel(spec: SpeedwooferSpec = SPEC):
    """3/4 in MDF rear board, flush inside the wraparound shell."""
    w, d, h = spec.width_mm, spec.depth_mm, spec.height_mm
    t = spec.panel_thickness_mm
    rt = spec.rear_panel_thickness_mm
    bottom = spec.body_bottom_z_mm
    panel = box(t, w - t, d - rt, d, bottom + t, h - t)

    # Rear-vented slot port through the lower rear panel.
    px0, px1 = spec.port_x_range_mm
    pz0, pz1 = spec.port_z_range_mm
    slot = rounded_slab_y(px0, px1, pz0, pz1, spec.port_radius_mm, d - rt - 1.0, d + 1.0)
    panel = panel - slot

    # Shallow recess for the amplifier plate.
    pcx, pcz = spec.amp_center_x_mm, spec.amp_center_z_mm
    pw, ph = spec.amp_pocket_size_mm
    pocket = rounded_slab_y(
        pcx - pw / 2.0, pcx + pw / 2.0,
        pcz - ph / 2.0, pcz + ph / 2.0,
        3.6, d - spec.amp_recess_mm, d + 1.0,
    )
    panel = panel - pocket
    return panel


def build_brace(spec: SpeedwooferSpec = SPEC):
    """Internal cross-brace visible through the open rear when the panel is hidden."""
    w, h = spec.width_mm, spec.height_mm
    t = spec.panel_thickness_mm
    bottom = spec.body_bottom_z_mm
    y0 = 205.0
    brace = box(t, w - t, y0, y0 + t, bottom + t, h - t)
    cx = w / 2.0
    zc = 213.0
    for sign in (-1.0, 1.0):
        wcx = cx + sign * 91.0
        window = rounded_slab_y(
            wcx - 43.0, wcx + 43.0, zc - 112.0, zc + 112.0, 22.0, y0 - 1.0, y0 + t + 1.0
        )
        brace = brace - window
    return brace


def build_port(spec: SpeedwooferSpec = SPEC):
    """Slot-port duct: a bottomless channel running forward from the rear slot."""
    px0, px1 = spec.port_x_range_mm
    pz0, pz1 = spec.port_z_range_mm
    y0, y1 = spec.port_duct_y_range_mm
    wall = spec.port_duct_wall_mm
    outer = box(px0 - wall, px1 + wall, y0, y1, pz0, pz1 + spec.port_duct_top_mm)
    channel = rounded_slab_y(px0, px1, pz0 - 3.0, pz1, spec.port_radius_mm, y0 - 1.0, y1 + 1.0)
    return outer - channel


# ---------------------------------------------------------------------------
# front baffle, plugs, plinth, wordmark
# ---------------------------------------------------------------------------
def build_front_baffle(spec: SpeedwooferSpec = SPEC):
    """1 in laminated MDF baffle with the 10 in driver cut-out and rounded front edges."""
    w, h = spec.width_mm, spec.height_mm
    bottom = spec.body_bottom_z_mm
    baffle = box(0.0, w, 0.0, spec.baffle_thickness_mm, bottom, h)
    front_face_edges = baffle.edges().filter_by_position(Axis.Y, -0.01, 0.01)
    baffle = try_fillet(baffle, front_face_edges, spec.baffle_corner_radius_mm)
    hole = cyl_y(
        w / 2.0, spec.driver_center_z_mm, spec.driver_hole_dia_mm,
        -1.0, spec.baffle_thickness_mm + 1.0,
    )
    return baffle - hole


def build_baffle_plug(spec: SpeedwooferSpec = SPEC):
    """Black plastic screw cap for one front-baffle corner."""
    x, z = spec.baffle_plug_positions_mm[0]
    plug = cyl_y(x, z, spec.baffle_plug_dia_mm, -spec.baffle_plug_height_mm, 0.0)
    plug = plug - cyl_y(x, z, 7.0, -spec.baffle_plug_height_mm - 1.0, 0.5)
    return plug


def build_plinth(spec: SpeedwooferSpec = SPEC):
    """High-gloss lower front strip with the curved (convex-up) upper lip."""
    plinth = slab(_plinth_outline(spec), XZ_TO_NEG_Y, (0.0, 0.0, 0.0), spec.plinth_protrusion_mm)
    front_edges = plinth.edges().filter_by_position(
        Axis.Y, -spec.plinth_protrusion_mm - 0.01, -spec.plinth_protrusion_mm + 0.01
    )
    # Keep only the outer loop on the front plane (skip tiny seam edges).
    front_edges = [e for e in front_edges if getattr(e, "length", 0.0) > 2.0]
    return try_fillet(plinth, front_edges, 1.6)


def build_front_logo(spec: SpeedwooferSpec = SPEC):
    """Raised RSL icon + italic 'Speedwoofer' wordmark on the gloss plinth."""
    word = "Speedwoofer"
    word_h = spec.logo_height_mm
    icon_h = word_h * 1.16
    word_w = font.text_width(word, word_h, spacing=0.55, italic=0.28)
    icon_w = icon_h / 6.0 * 10.5
    gap = 3.5
    total = icon_w + gap + word_w
    left = spec.logo_center_x_mm - total / 2.0
    zc = spec.logo_center_z_mm

    icon_local = font.rsl_icon(
        height=icon_h, origin_u=left, origin_z=zc - icon_h / 2.0,
        thickness=spec.logo_thickness_mm, fuse=True,
    )
    word_local = font.text_solid(
        word, height=word_h, origin_u=left + icon_w + gap, origin_z=zc - 4.0,
        thickness=spec.logo_thickness_mm, italic=0.28, spacing=0.55, fuse=True,
    )
    local = icon_local + word_local if not isinstance(icon_local, Compound) or not isinstance(word_local, Compound) else Compound(children=[icon_local, word_local])
    return font.place_front(local, x=0.0, y=-spec.plinth_protrusion_mm, z=0.0)


# ---------------------------------------------------------------------------
# feet
# ---------------------------------------------------------------------------
def build_foot(spec: SpeedwooferSpec = SPEC):
    """Rubber isolator: two pucks with a waisted groove, 22 mm tall."""
    sel = spec.foot_centers_mm[0]
    x, y = sel
    h = spec.feet_height_mm
    r = spec.foot_dia_mm / 2.0
    rw = spec.foot_waist_dia_mm / 2.0
    bottom = cyl_z(x, y, 2 * r, 0.0, h * 0.43)
    waist = cyl_z(x, y, 2 * rw, h * 0.34, h * 0.66)
    top = cyl_z(x, y, 2 * r * 0.96, h * 0.57, h)
    foot = bottom + waist + top
    try:
        foot = try_fillet(foot, foot.edges().filter_by_position(Axis.Z, 0.0, 0.01), 2.0)
    except Exception:
        pass
    return foot


# ---------------------------------------------------------------------------
# 10 in cast-frame woofer
# ---------------------------------------------------------------------------
def build_driver_frame(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    yf = spec.driver_flange_front_y_mm
    ring = round_slab_y(cx, cz, spec.driver_flange_od_mm, yf, 0.0)
    ring = ring - cyl_y(cx, cz, spec.driver_flange_id_mm, yf - 1.0, 1.0)
    ring = try_fillet(ring, ring.edges().filter_by_position(Axis.Y, yf - 0.01, yf + 0.01), 1.6)
    return ring


def build_driver_basket(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    y0, y1 = spec.driver_basket_y_mm
    return ring_y(cx, cz, spec.driver_basket_od_mm, spec.driver_basket_id_mm, y0, y1)


def build_driver_motor(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    y0, y1 = spec.driver_motor_y_mm
    md = spec.driver_motor_dia_mm
    front_plate = cyl_y(cx, cz, md * 1.18, y0, y0 + 8.0)
    magnet = cyl_y(cx, cz, md, y0 + 8.0, y1 - 8.0)
    rear_plate = cyl_y(cx, cz, md * 1.18, y1 - 8.0, y1)
    return front_plate + magnet + rear_plate


def build_driver_surround(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    torus = Torus(spec.driver_surround_major_r_mm, spec.driver_surround_tube_r_mm)
    return Pos(cx, spec.driver_surround_center_y_mm, cz) * Rot(-90, 0, 0) * torus


def build_driver_cone(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    y0, y1 = spec.driver_cone_outer_y_mm, spec.driver_cone_inner_y_mm
    height = y1 - y0
    cone = Cone(spec.driver_cone_outer_r_mm, spec.driver_cone_inner_r_mm, height)
    return Pos(cx, (y0 + y1) / 2.0, cz) * Rot(-90, 0, 0) * cone


def build_driver_dustcap(spec: SpeedwooferSpec = SPEC):
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    base_r = spec.driver_dustcap_dia_mm / 2.0
    height = spec.driver_dustcap_height_mm
    base_y = spec.driver_dustcap_base_y_mm
    radius = (base_r * base_r + height * height) / (2.0 * height)
    center_y = base_y - height + radius
    cap = Pos(cx, center_y, cz) * Sphere(radius)
    keep = box(cx - base_r - 10, cx + base_r + 10, -80.0, base_y, cz - base_r - 10, cz + base_r + 10)
    return cap & keep


def build_driver_screw(spec: SpeedwooferSpec = SPEC):
    """One pan-head driver screw at the 12 o'clock bolt-circle position."""
    cx, cz = spec.width_mm / 2.0, spec.driver_center_z_mm
    angle = math.radians(90.0 + 360.0 / (2.0 * spec.driver_screw_count))
    x = cx + spec.driver_bolt_circle_dia_mm / 2.0 * math.cos(angle)
    z = cz + spec.driver_bolt_circle_dia_mm / 2.0 * math.sin(angle)
    yf = spec.driver_flange_front_y_mm
    screw = cyl_y(x, z, spec.driver_screw_dia_mm, yf - spec.driver_screw_height_mm, yf + 0.2)
    # Small cross-slot so the screws read as fasteners in the viewer.
    sx = spec.driver_screw_dia_mm * 0.62
    slot = box(x - sx / 2.0, x + sx / 2.0, yf - 0.5, yf + 0.4, z - 0.45, z + 0.45)
    slot2 = box(x - 0.45, x + 0.45, yf - 0.5, yf + 0.4, z - sx / 2.0, z + sx / 2.0)
    return screw - slot - slot2


def _driver_badge_center(spec: SpeedwooferSpec) -> tuple[float, float]:
    # RSL badge sits on the flange ring at 6 o'clock.
    return spec.width_mm / 2.0, spec.driver_center_z_mm - 122.0


def build_driver_badge(spec: SpeedwooferSpec = SPEC):
    cx, bz = _driver_badge_center(spec)
    bw, bh = spec.driver_badge_size_mm
    yf = spec.driver_flange_front_y_mm
    return rounded_slab_y(
        cx - bw / 2.0, cx + bw / 2.0, bz - bh / 2.0, bz + bh / 2.0, 1.3,
        yf - spec.driver_badge_thickness_mm, yf + 0.2,
    )


def build_driver_badge_mark(spec: SpeedwooferSpec = SPEC):
    cx, bz = _driver_badge_center(spec)
    yf = spec.driver_flange_front_y_mm - spec.driver_badge_thickness_mm
    text = "RSL"
    h = 4.2
    w = font.text_width(text, h, spacing=0.35)
    local = font.text_solid(text, height=h, origin_u=0.0, origin_z=0.0, thickness=0.22, spacing=0.35, stroke=0.72, fuse=True)
    return font.place_front(local, x=cx - w / 2.0, y=yf, z=bz - h / 2.0)


# ---------------------------------------------------------------------------
# removable full-baffle cloth grille
# ---------------------------------------------------------------------------
def build_grille(spec: SpeedwooferSpec = SPEC):
    """Hollow cloth-covered grille shell that slips over the front baffle."""
    x0 = spec.grille_side_margin_mm
    x1 = spec.width_mm - spec.grille_side_margin_mm
    ztop = spec.height_mm - spec.grille_top_margin_mm
    wall = spec.grille_wall_mm
    depth = spec.grille_depth_mm
    outer = _curve_solid_y(
        x0, x1, ztop, spec.grille_corner_r_mm,
        spec.grille_front_y_mm, 0.0, spec.grille_bottom_z,
    )
    inner_ztop = ztop - wall
    inner = _curve_solid_y(
        x0 + wall, x1 - wall, inner_ztop, 4.0,
        spec.grille_skin_back_y_mm, 0.5,
        lambda x: spec.grille_bottom_z(x) + wall,
    )
    grille = outer - inner
    front_edges = [
        e for e in grille.edges().filter_by_position(
            Axis.Y, spec.grille_front_y_mm - 0.01, spec.grille_front_y_mm + 0.01
        )
        if getattr(e, "length", 0.0) > 3.0
    ]
    return try_fillet(grille, front_edges, 3.0)


# ---------------------------------------------------------------------------
# XDR-400W amplifier plate and controls
# ---------------------------------------------------------------------------
def _amp_xyz(spec: SpeedwooferSpec, u: float, v: float) -> tuple[float, float]:
    """Rear-view plate coordinates (u right, v up) -> world (X, Z).

    ``u`` and ``v`` are measured on the rear face as seen from behind, so +u
    runs toward world -X.
    """
    return spec.amp_center_x_mm - u, spec.amp_center_z_mm + v


def build_amp_plate(spec: SpeedwooferSpec = SPEC):
    pcx, pcz = spec.amp_center_x_mm, spec.amp_center_z_mm
    return rounded_slab_y(
        pcx - spec.amp_width_mm / 2.0, pcx + spec.amp_width_mm / 2.0,
        pcz - spec.amp_height_mm / 2.0, pcz + spec.amp_height_mm / 2.0,
        spec.amp_corner_radius_mm, spec.amp_back_y_mm, spec.amp_face_y_mm,
    )


def _amp_screw_positions(spec: SpeedwooferSpec) -> list[tuple[float, float]]:
    hu = spec.amp_width_mm / 2.0 - spec.amp_screw_inset_mm
    hv = spec.amp_height_mm / 2.0 - spec.amp_screw_inset_mm
    return [
        (-hu, hv), (0.0, hv), (hu, hv),
        (-hu, 28.0), (hu, 28.0),
        (-hu, -28.0), (hu, -28.0),
        (-hu, -hv), (0.0, -hv), (hu, -hv),
    ]


def build_amp_screw(spec: SpeedwooferSpec = SPEC):
    u, v = _amp_screw_positions(spec)[0]
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    head = cyl_y(x, z, spec.amp_screw_dia_mm, s - 0.2, s + spec.amp_screw_height_mm)
    slot = box(x - 0.5, x + 0.5, s + 0.3, s + 1.2, z - 2.0, z + 2.0)
    return head - slot


def build_amp_knob(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_knob_positions_mm[0]
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    base = cyl_y(x, z, spec.amp_knob_flange_dia_mm, s - 0.2, s + 2.0)
    body = cyl_y(x, z, spec.amp_knob_dia_mm, s + 2.0, s + spec.amp_knob_length_mm)
    knob = base + body
    return try_fillet(
        knob,
        knob.edges().filter_by_position(Axis.Y, s + spec.amp_knob_length_mm - 0.01, s + spec.amp_knob_length_mm + 0.01),
        0.9,
    )


def _knob_mark(spec: SpeedwooferSpec, x: float, z: float, angle_deg: float):
    s = spec.amp_face_y_mm + spec.amp_knob_length_mm
    a = math.radians(angle_deg)
    ux, uz = math.cos(a), math.sin(a)
    px, pz = -uz, ux
    r0, r1, halfw = 1.6, 6.6, 0.55
    pts = []
    for r, w in ((r0, -halfw), (r1, -halfw), (r1, halfw), (r0, halfw)):
        pts.append((x + ux * r + px * w, z + uz * r + pz * w))
    return prism_xz(pts, s - 0.05, s + 0.25)


def build_amp_knob_marks(spec: SpeedwooferSpec = SPEC):
    marks = []
    for (u, v), angle in zip(spec.amp_knob_positions_mm, spec.amp_knob_angles_deg):
        x, z = _amp_xyz(spec, u, v)
        marks.append(_knob_mark(spec, x, z, angle))
    return Compound(children=marks)


def _binding_post(spec: SpeedwooferSpec, index: int):
    u, v, _color = spec.amp_binding_positions_mm[index]
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    length = spec.amp_binding_length_mm
    flange = cyl_y(x, z, 16.0, s - 0.2, s + 1.8)
    body = cyl_y(x, z, 12.8, s + 1.8, s + length)
    colored = flange + body
    colored = try_fillet(
        colored,
        colored.edges().filter_by_position(Axis.Y, s + length - 0.01, s + length + 0.01),
        0.8,
    )
    # Gold collar and centre contact.
    collar = ring_y(x, z, 15.8, 13.2, s + 2.2, s + 4.6)
    centre = cyl_y(x, z, 5.8, s + length - 0.8, s + length + 0.6)
    gold = collar + centre
    return colored, gold


def build_amp_binding_red(spec: SpeedwooferSpec = SPEC):
    return _binding_post(spec, 0)[0]


def build_amp_binding_black(spec: SpeedwooferSpec = SPEC):
    return _binding_post(spec, 2)[0]


def _rca(spec: SpeedwooferSpec, index: int):
    u, v, _color = spec.amp_rca_positions_mm[index]
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    outer = ring_y(x, z, 12.8, 9.0, s - 0.2, s + 2.8)
    dielectric = ring_y(x, z, 6.4, 2.6, s + 2.6, s + 7.0)
    colored = outer + dielectric
    barrel = ring_y(x, z, 9.0, 6.4, s + 2.6, s + 8.6)
    pin = cyl_y(x, z, 2.2, s + 2.6, s + spec.amp_rca_protrusion_mm)
    gold = barrel + pin
    return colored, gold


def build_amp_rca_white(spec: SpeedwooferSpec = SPEC):
    return _rca(spec, 0)[0]


def build_amp_rca_red(spec: SpeedwooferSpec = SPEC):
    return _rca(spec, 1)[0]


def build_amp_rca_gold(spec: SpeedwooferSpec = SPEC):
    golds = [_rca(spec, i)[1] for i in (0, 1, 2, 3)]
    return Compound(children=golds)


def build_amp_led(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_led_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    bezel = ring_y(x, z, 8.6, 5.4, s - 0.2, s + 1.6)
    lens = cyl_y(x, z, 5.2, s + 0.6, s + 2.1)
    return bezel + lens


def build_amp_button(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_wireless_button_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    bezel = ring_y(x, z, 8.2, 5.8, s - 0.2, s + 1.2)
    button = cyl_y(x, z, 5.4, s + 0.4, s + 2.4)
    return bezel + button


def build_amp_lfe_switch(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_lfe_switch_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    base = rounded_slab_y(x - 4.8, x + 4.8, z - 3.2, z + 3.2, 1.2, s - 0.2, s + 1.2)
    nub = rounded_slab_y(x - 3.8, x - 0.6, z - 1.5, z + 1.5, 0.6, s + 1.0, s + 3.2)
    return base + nub


def _auto_toggle_parts(spec: SpeedwooferSpec):
    u, v = spec.amp_auto_toggle_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    base = ring_y(x, z, 10.5, 5.0, s - 0.2, s + 1.6)
    base = base + cyl_y(x, z, 6.5, s + 0.2, s + 2.4)
    # Lever angled to look like the rear product photo.
    axis = Rot(-90, 0, 0) * Cylinder(1.7, 8.8)
    lever = Pos(x, s + 2.0, z) * Rot(0, 0, 32.0) * axis
    # Shift the cylinder so its lower end sits at the toggle pivot.
    direction = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)), 0.0)
    lever = Pos(direction[0] * 4.4, direction[1] * 4.4, 0.0) * lever
    return base, lever


def build_amp_toggle_base(spec: SpeedwooferSpec = SPEC):
    return _auto_toggle_parts(spec)[0]


def build_amp_toggle_lever(spec: SpeedwooferSpec = SPEC):
    return _auto_toggle_parts(spec)[1]


def build_amp_ground_screw(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_ground_screw_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    head = cyl_y(x, z, 11.0, s - 0.2, s + 1.4)
    boss = cyl_y(x, z, 7.0, s + 1.4, s + 3.2)
    body = head + boss
    slot = box(x - 5.2, x + 5.2, s + 2.4, s + 4.0, z - 0.55, z + 0.55)
    return body - slot


def build_amp_power_switch(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_rocker_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    frame = rounded_slab_y(x - 7.8, x + 7.8, z - 13.0, z + 13.0, 1.4, s - 0.2, s + 2.2)
    # Tilted rocker: wedge in YZ, extruded along X.
    zb, zt = z - 10.3, z + 10.3
    pts = [(s + 1.0, zb), (s + 5.0, zb), (s + 2.2, zt), (s + 1.0, zt)]
    rocker = prism_xz_pts_yz(pts, x - 5.6, x + 5.6)
    return frame + rocker


def prism_xz_pts_yz(yz_pts, x0: float, x1: float):
    """Extrude a YZ-profile polygon along X (used for the tilted rocker switch)."""
    from build123d import Polyline, make_face as _make_face, extrude as _extrude

    face = _make_face(Polyline(*yz_pts, close=True))
    solid = _extrude(face, amount=x1 - x0)
    # Local sketch X -> world Y, sketch Y -> world Z, local +z -> world +X.
    return place(solid, (x0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))


def build_amp_power_switch_dot(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_rocker_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    # A tiny white indicator dot on the upper half of the rocker face.
    dot = cyl_y(x, z + 6.2, 2.2, s + 2.6, s + 3.9)
    return dot


def build_amp_fuse_strip(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_fuse_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    return rounded_slab_y(x - 6.2, x + 6.2, z - 23.2, z + 23.2, 2.2, s - 0.2, s + 1.5)


def build_amp_fuse_drawer(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_fuse_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    drawer = rounded_slab_y(x - 3.8, x + 3.8, z - 8.2, z + 8.2, 1.2, s + 1.3, s + 3.8)
    slot = box(x - 2.2, x + 2.2, s + 3.2, s + 4.2, z - 5.2, z + 0.2)
    return drawer - slot


def build_amp_fuse_screw(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_fuse_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    return cyl_y(x, z + 19.0, 4.6, s + 1.2, s + 2.2)


def build_amp_inlet(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_inlet_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    local = [
        (-19.5, -9.0), (-14.0, -15.5), (14.0, -15.5), (19.5, -9.0),
        (19.5, 9.0), (14.0, 15.5), (-14.0, 15.5), (-19.5, 9.0),
    ]
    # Rear-view u runs toward world -X.
    pts = [(x - pu, z + pv) for pu, pv in local]
    flange = prism_xz(pts, s - 0.2, s + 2.0)
    cavity = rounded_slab_y(x - 14.0, x + 14.0, z - 9.5, z + 9.5, 2.8, s + 0.5, s + 2.6)
    body = flange - cavity
    # Two small mounting-ears holes (side notches) read as the IEC flange.
    for su in (-1.0, 1.0):
        hole = cyl_y(x + su * 16.5, z, 3.4, s - 0.5, s + 2.5)
        body = body - hole
    return body


def build_amp_inlet_pins(spec: SpeedwooferSpec = SPEC):
    u, v = spec.amp_inlet_uv_mm
    x, z = _amp_xyz(spec, u, v)
    s = spec.amp_face_y_mm
    left = box(x + 3.2, x + 8.2, s + 0.4, s + 1.8, z - 4.0, z - 2.2)
    right = box(x - 8.2, x - 3.2, s + 0.4, s + 1.8, z - 4.0, z - 2.2)
    earth = box(x - 1.2, x + 1.2, s + 0.5, s + 1.9, z + 1.6, z + 6.2)
    return left + right + earth


# --- printed legends and wordmark on the amplifier plate --------------------
def _legend(spec: SpeedwooferSpec, text: str, u: float, v: float, height: float, align: str = "left"):
    width = font.text_width(text, height, spacing=0.45)
    if align == "center":
        u = u - width / 2.0
    elif align == "right":
        u = u - width
    local = font.text_solid(
        text, height=height, origin_u=0.0, origin_z=0.0, thickness=0.16,
        spacing=0.45, stroke=0.18 * height, fuse=True,
    )
    return font.place_rear(local, x=spec.amp_center_x_mm - u, y=spec.amp_face_y_mm, z=spec.amp_center_z_mm + v)


def build_amp_wordmark(spec: SpeedwooferSpec = SPEC):
    """RSL icon + SPEAKERS + XDR-400W and small descriptors (upper-left print).

    ``u`` is the rear-view horizontal coordinate: image-left is negative, so
    the large wordmark occupies the left half of the plate (u = -104..-6).
    """
    s = spec.amp_face_y_mm
    cx, cz = spec.amp_center_x_mm, spec.amp_center_z_mm
    pieces = []

    group_left = -104.0
    icon_h = 14.0
    icon = font.rsl_icon(height=icon_h, origin_u=0.0, origin_z=0.0, thickness=0.16, fuse=True)
    pieces.append(font.place_rear(icon, x=cx - group_left, y=s, z=cz + 60.3))

    word_h = 11.5
    word_left = group_left + 25.4 + 3.5
    words = font.text_solid(
        "SPEAKERS", height=word_h, origin_u=0.0, origin_z=0.0,
        thickness=0.16, spacing=0.55, fuse=True,
    )
    pieces.append(font.place_rear(words, x=cx - word_left, y=s, z=cz + 61.5))

    xdr = font.text_solid(
        "XDR-400W", height=8.0, origin_u=0.0, origin_z=0.0,
        thickness=0.16, spacing=0.55, fuse=True,
    )
    pieces.append(font.place_rear(xdr, x=cx - (-96.0), y=s, z=cz + 49.5))

    for text, v in (("DSP AMPLIFIER", 53.0), ("WIRELESS RECEIVER", 49.3)):
        local = font.text_solid(
            text, height=2.6, origin_u=0.0, origin_z=0.0, thickness=0.16,
            spacing=0.45, stroke=0.18 * 2.6, fuse=True,
        )
        pieces.append(font.place_rear(local, x=cx - (-44.0), y=s, z=cz + v))

    return Compound(children=pieces)


def build_amp_legends(spec: SpeedwooferSpec = SPEC) -> list:
    """Small control legends, each returned as its own body."""
    items = [
        ("POWER", 66.0, 78.8, 2.9, "center"),
        ("WIRELESS", 44.0, 58.3, 2.6, "left"),
        ("VOLUME", 83.0, 40.0, 2.9, "left"),
        ("CROSSOVER", 83.0, 19.5, 2.9, "left"),
        ("PHASE", 83.0, -0.5, 2.9, "left"),
        ("AUTO POWER", 67.8, -15.0, 2.6, "center"),
        ("SPEAKER LEVEL INPUT", 22.0, -24.5, 2.6, "center"),
        ("LEFT", 10.5, -72.5, 2.4, "center"),
        ("RIGHT", 32.5, -72.5, 2.4, "center"),
        ("LFE IN", 49.5, -41.8, 2.7, "center"),
        ("LINE IN", 84.5, -41.8, 2.6, "left"),
        ("LINE OUT", 84.5, -57.3, 2.6, "left"),
        ("POWER", -31.3, -30.5, 2.7, "center"),
        ("INPUT VOLTAGE", -51.4, -78.5, 2.4, "center"),
        ("CAUTION", -72.0, 20.0, 4.6, "center"),
        ("FOR INDOOR USE ONLY", -72.0, 10.0, 2.5, "center"),
    ]
    return [_legend(spec, text, u, v, h, align) for text, u, v, h, align in items]


# ---------------------------------------------------------------------------
# rear product label
# ---------------------------------------------------------------------------
def build_label_paper(spec: SpeedwooferSpec = SPEC):
    cx = spec.width_mm / 2.0
    cz = spec.label_center_z_mm
    lw, lh = spec.label_size_mm
    return rounded_slab_y(
        cx - lw / 2.0, cx + lw / 2.0, cz - lh / 2.0, cz + lh / 2.0, 1.2,
        spec.depth_mm, spec.depth_mm + spec.label_thickness_mm,
    )


def build_label_ink(spec: SpeedwooferSpec = SPEC):
    """Dark print plate: 10SMK2 title, fine print, barcode and part number."""
    y = spec.depth_mm + spec.label_thickness_mm
    x_right = spec.width_mm / 2.0 + spec.label_size_mm[0] / 2.0
    z0 = spec.label_center_z_mm - spec.label_size_mm[1] / 2.0
    pieces = []

    def add_text(text, u0, v0, h, spacing=0.45, stroke=None, fuse=True):
        local = font.text_solid(
            text, height=h, origin_u=u0, origin_z=v0, thickness=0.12,
            spacing=spacing, stroke=stroke if stroke is not None else 0.2 * h, fuse=fuse,
        )
        pieces.append(font.place_rear(local, x=x_right, y=y, z=z0))

    icon_h = 7.2
    icon = font.rsl_icon(height=icon_h, origin_u=2.4, origin_z=32.4, thickness=0.12, fuse=True)
    pieces.append(font.place_rear(icon, x=x_right, y=y, z=z0))
    add_text("10SMK2", 17.0, 31.8, 8.0, spacing=0.35, stroke=1.4)
    # Centre fine-print lines at u = 31.
    for text, v, h in (
        ("DESIGNED AND ENGINEERED", 27.2, 1.7),
        ("IN LOS ANGELES CA USA", 24.7, 1.7),
        ("MADE IN CHINA", 10.4, 1.7),
    ):
        w = font.text_width(text, h, spacing=0.4)
        add_text(text, 31.0 - w / 2.0, v, h, spacing=0.4, stroke=0.17 * h)
    # Barcode block (varied bar widths).
    def ink_rect(u0, u1, v0, v1):
        # Local label u runs toward world -X when viewed from behind.
        return box(x_right - u1, x_right - u0, y - 0.05, y + 0.12, z0 + v0, z0 + v1)

    widths = [0.9, 0.35, 0.6, 0.35, 0.35, 0.9, 0.55, 0.35, 0.75, 0.35, 0.45, 0.55,
              0.35, 0.9, 0.35, 0.55, 0.7, 0.35, 0.45, 0.9, 0.35, 0.6]
    gap = 0.55
    total = sum(widths) + gap * (len(widths) - 1)
    u = 31.0 - total / 2.0
    for w in widths:
        pieces.append(ink_rect(u, u + w, 13.4, 20.2))
        u += w + gap
    # Bottom part-number line, centred.
    text = "R10S2SFVTMB - BLACK PVC"
    w = font.text_width(text, 2.0, spacing=0.4)
    add_text(text, 31.0 - w / 2.0, 3.2, 2.0, spacing=0.4, stroke=0.36)
    # Thin rules above and below the fine print / barcode.
    pieces.append(ink_rect(3.0, 59.0, 29.2, 29.8))
    pieces.append(ink_rect(3.0, 59.0, 8.2, 8.7))
    return Compound(children=pieces)


# ---------------------------------------------------------------------------
# assembly views
# ---------------------------------------------------------------------------
def _add(instances: list[AssemblyInstance], name: str, part_key: str, group: str, body) -> None:
    instances.append(AssemblyInstance(name, part_key, group, body))


def build_instances(spec: SpeedwooferSpec = SPEC, include_grille: bool = True) -> list[AssemblyInstance]:
    """Every placed body in the model frame, grouped by viewer node."""
    w, h = spec.width_mm, spec.height_mm
    cx = w / 2.0
    instances: list[AssemblyInstance] = []

    # --- cabinet / rear / structure ------------------------------------------
    _add(instances, "cabinet", "cabinet-shell", "cabinet", build_cabinet(spec))
    _add(instances, "rear-panel", "rear-panel", "rear_panel", build_rear_panel(spec))
    _add(instances, "internal-brace", "internal-brace", "brace", build_brace(spec))

    # --- front baffle and corner plugs ---------------------------------------
    _add(instances, "front-baffle", "front-baffle", "front_baffle", build_front_baffle(spec))
    plug = build_baffle_plug(spec)
    for i, (px, pz) in enumerate(spec.baffle_plug_positions_mm, start=1):
        moved = plug.moved(Pos(px - spec.baffle_plug_positions_mm[0][0], 0.0, pz - spec.baffle_plug_positions_mm[0][1]))
        _add(instances, f"baffle-plug-{i}", "baffle-plug", "front_baffle", moved)

    # --- plinth and wordmark ---------------------------------------------------
    _add(instances, "plinth", "plinth", "plinth", build_plinth(spec))
    _add(instances, "front-wordmark", "front-wordmark", "front_logo", build_front_logo(spec))

    # --- feet -------------------------------------------------------------------
    foot = build_foot(spec)
    fx0, fy0 = spec.foot_centers_mm[0]
    for i, (fx, fy) in enumerate(spec.foot_centers_mm, start=1):
        moved = foot.moved(Pos(fx - fx0, fy - fy0, 0.0))
        _add(instances, f"foot-{i}", "foot", "feet", moved)

    # --- 10 in woofer -------------------------------------------------------------
    _add(instances, "driver-frame", "driver-frame", "woofer", build_driver_frame(spec))
    _add(instances, "driver-basket", "driver-basket", "woofer", build_driver_basket(spec))
    _add(instances, "driver-motor", "driver-motor", "woofer", build_driver_motor(spec))
    _add(instances, "driver-surround", "driver-surround", "woofer", build_driver_surround(spec))
    _add(instances, "driver-cone", "driver-cone", "woofer", build_driver_cone(spec))
    _add(instances, "driver-dustcap", "driver-dustcap", "woofer", build_driver_dustcap(spec))
    screw = build_driver_screw(spec)
    for i in range(spec.driver_screw_count):
        # Rotate the representative screw about the driver axis (world Y).
        angle = 360.0 / spec.driver_screw_count * i
        moved = Pos(cx, 0.0, spec.driver_center_z_mm) * Rot(0, angle, 0) * Pos(-cx, 0.0, -spec.driver_center_z_mm) * screw
        _add(instances, f"driver-screw-{i + 1}", "driver-screw", "woofer", moved)
    _add(instances, "driver-badge", "driver-badge", "woofer", build_driver_badge(spec))
    _add(instances, "driver-badge-mark", "driver-badge-mark", "woofer", build_driver_badge_mark(spec))

    # --- grille (optional) ---------------------------------------------------------
    if include_grille:
        _add(instances, "grille", "grille", "grille", build_grille(spec))

    # --- rear slot-port duct -------------------------------------------------------
    _add(instances, "port-duct", "port-duct", "port", build_port(spec))

    # --- XDR-400W amplifier -----------------------------------------------------------
    _add(instances, "amp-plate", "amp-plate", "amplifier", build_amp_plate(spec))
    amp_screw = build_amp_screw(spec)
    s0u, s0v = _amp_screw_positions(spec)[0]
    x0, z0 = _amp_xyz(spec, s0u, s0v)
    for i, (u, v) in enumerate(_amp_screw_positions(spec), start=1):
        x, z = _amp_xyz(spec, u, v)
        _add(instances, f"amp-screw-{i}", "amp-screw", "amplifier", amp_screw.moved(Pos(x - x0, 0.0, z - z0)))

    knob = build_amp_knob(spec)
    k0x, k0z = _amp_xyz(spec, *spec.amp_knob_positions_mm[0])
    for i, (u, v) in enumerate(spec.amp_knob_positions_mm, start=1):
        x, z = _amp_xyz(spec, u, v)
        _add(instances, f"amp-knob-{i}", "amp-knob", "amplifier", knob.moved(Pos(x - k0x, 0.0, z - k0z)))
    _add(instances, "amp-knob-marks", "amp-knob-mark", "amplifier", build_amp_knob_marks(spec))

    for color, key, builder, cols in (
        ("red", "amp-binding-red", build_amp_binding_red, (0, 1)),
        ("black", "amp-binding-black", build_amp_binding_black, (2, 3)),
    ):
        body = builder(spec)
        u0, v0, _ = spec.amp_binding_positions_mm[cols[0]]
        bx0, bz0 = _amp_xyz(spec, u0, v0)
        for idx in cols:
            u, v, _c = spec.amp_binding_positions_mm[idx]
            x, z = _amp_xyz(spec, u, v)
            _add(instances, f"{key}-{idx + 1}", key, "amplifier", body.moved(Pos(x - bx0, 0.0, z - bz0)))
    # one gold collar+tip body per binding post
    post_pairs = [(0, 0), (1, 1), (2, 2), (3, 3)]
    for idx in range(4):
        u, v, _c = spec.amp_binding_positions_mm[idx]
        body = _binding_post(spec, idx)[1]
        _add(instances, f"amp-binding-gold-{idx + 1}", "amp-binding-gold", "amplifier", body)

    for key, builder, idxs in (
        ("amp-rca-white", build_amp_rca_white, (0, 2)),
        ("amp-rca-red", build_amp_rca_red, (1, 3)),
    ):
        body = builder(spec)
        u0, v0, _ = spec.amp_rca_positions_mm[idxs[0]]
        rx0, rz0 = _amp_xyz(spec, u0, v0)
        for idx in idxs:
            u, v, _c = spec.amp_rca_positions_mm[idx]
            x, z = _amp_xyz(spec, u, v)
            _add(instances, f"{key}-{idx + 1}", key, "amplifier", body.moved(Pos(x - rx0, 0.0, z - rz0)))
    for idx in range(4):
        _add(instances, f"amp-rca-gold-{idx + 1}", "amp-rca-gold", "amplifier", _rca(spec, idx)[1])

    _add(instances, "amp-led", "amp-led", "amplifier", build_amp_led(spec))
    _add(instances, "amp-wireless-button", "amp-button", "amplifier", build_amp_button(spec))
    _add(instances, "amp-lfe-switch", "amp-lfe-switch", "amplifier", build_amp_lfe_switch(spec))
    _add(instances, "amp-auto-toggle-base", "amp-toggle-base", "amplifier", build_amp_toggle_base(spec))
    _add(instances, "amp-toggle-lever", "amp-toggle-lever", "amplifier", build_amp_toggle_lever(spec))
    _add(instances, "amp-ground-screw", "amp-ground-screw", "amplifier", build_amp_ground_screw(spec))
    _add(instances, "amp-power-switch", "amp-power-switch", "amplifier", build_amp_power_switch(spec))
    _add(instances, "amp-power-switch-dot", "amp-power-switch-dot", "amplifier", build_amp_power_switch_dot(spec))
    _add(instances, "amp-fuse-strip", "amp-fuse-strip", "amplifier", build_amp_fuse_strip(spec))
    _add(instances, "amp-fuse-drawer", "amp-fuse-drawer", "amplifier", build_amp_fuse_drawer(spec))
    _add(instances, "amp-fuse-screw-top", "amp-fuse-screw", "amplifier", build_amp_fuse_screw(spec))
    _add(
        instances, "amp-fuse-screw-bottom", "amp-fuse-screw", "amplifier",
        build_amp_fuse_screw(spec).moved(Pos(0.0, 0.0, -38.0)),
    )
    _add(instances, "amp-inlet", "amp-inlet", "amplifier", build_amp_inlet(spec))
    _add(instances, "amp-inlet-pins", "amp-inlet-pin", "amplifier", build_amp_inlet_pins(spec))
    _add(instances, "amp-wordmark", "amp-print", "amplifier", build_amp_wordmark(spec))
    for i, body in enumerate(build_amp_legends(spec), start=1):
        _add(instances, f"amp-legend-{i}", "amp-print", "amplifier", body)

    # --- rear product label -----------------------------------------------------------
    _add(instances, "label-paper", "label-paper", "rear_label", build_label_paper(spec))
    _add(instances, "label-ink", "label-ink", "rear_label", build_label_ink(spec))

    return instances


def build_assembly_compound(
    spec: SpeedwooferSpec = SPEC, include_grille: bool = False, label: str | None = None
) -> Compound:
    insts = build_instances(spec, include_grille=include_grille)
    return Compound(
        children=[inst.body for inst in insts],
        label=label or ("rsl-speedwoofer-10s-mkii" if not include_grille else "rsl-speedwoofer-10s-mkii-with-grille"),
    )


__all__ = [
    "BASE_NODES",
    "NODES",
    "NODE_PART_KEY",
    "build_amp_plate",
    "build_assembly_compound",
    "build_baffle_plug",
    "build_brace",
    "build_cabinet",
    "build_driver_badge",
    "build_driver_badge_mark",
    "build_driver_basket",
    "build_driver_cone",
    "build_driver_dustcap",
    "build_driver_frame",
    "build_driver_motor",
    "build_driver_screw",
    "build_driver_surround",
    "build_foot",
    "build_front_baffle",
    "build_front_logo",
    "build_grille",
    "build_instances",
    "build_label_ink",
    "build_label_paper",
    "build_plinth",
    "build_port",
    "build_rear_panel",
]
