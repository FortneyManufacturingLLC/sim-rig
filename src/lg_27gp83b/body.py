# SPDX-License-Identifier: CERN-OHL-S-2.0
"""LG UltraGear 27GP83B-B panel-head geometry (stand removed / VESA configuration).

Every dimension comes from :class:`lg_27gp83b.params.MonitorSpec`. The model
frame is +X right (seen from behind), +Y up and +Z from the front face (0) to
the back plane (depth_mm); the screen faces -Z.
"""
from __future__ import annotations

from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Compound,
    Pos,
    Rot,
    RectangleRounded,
    extrude,
    fillet,
)

from .geom import AssemblyInstance, box, cyl, rrect, slab
from .params import SPEC, MonitorSpec

#: Viewer / export node order (one layer per node).
HEAD_NODES: tuple[str, ...] = ("shell", "screen", "accent_ring", "emblem")

#: Viewer node -> exported part key.
NODE_PART_KEY: dict[str, str] = {
    "shell": "shell",
    "screen": "screen",
    "accent_ring": "accent-ring",
    "emblem": "emblem",
}


def _active_area_cut(spec: MonitorSpec):
    """The rounded screen pocket on the front face, from -0.5 mm to pocket depth."""
    w = spec.active_width_mm + 2.0 * spec.screen_pocket_clearance_mm
    h = spec.active_height_mm + 2.0 * spec.screen_pocket_clearance_mm
    return Pos(0, spec.screen_center_y_mm, -0.5) * extrude(
        RectangleRounded(w, h, 0.5), amount=0.5 + spec.screen_pocket_depth_mm
    )


def _ring_sketch(spec: MonitorSpec):
    return Circle(spec.ring_outer_r_mm) - Circle(spec.ring_inner_r_mm)


def _emblem_bar(spec: MonitorSpec, sign: int, height: float, z_center: float):
    """One slanted bar of the red emblem; sign -1 = left, +1 = right."""
    length, width = spec.emblem_bar_mm
    return (
        Pos(sign * spec.emblem_offset_x_mm, spec.emblem_center_y_mm, z_center)
        * Rot(0, 0, sign * spec.emblem_angle_deg)
        * Box(length, width, height)
    )


def build_shell(spec: MonitorSpec = SPEC):
    """Panel slab + round rear disc with knurl, VESA holes, I/O bay and cut-outs."""
    d = spec.depth_mm
    # --- front slab -----------------------------------------------------------
    body = extrude(RectangleRounded(spec.width_mm, spec.height_mm, 4.0), amount=spec.front_slab_mm)

    # --- big round rear disc ----------------------------------------------------
    disc = Pos(0, 0, spec.front_slab_mm) * extrude(
        Circle(spec.disc_dia_mm / 2.0), amount=d - spec.front_slab_mm
    )
    try:
        back_edges = disc.edges().filter_by_position(Axis.Z, d - 0.01, d + 0.01)
        disc = fillet(back_edges, spec.disc_fillet_mm)
    except Exception:  # fillet is cosmetic; keep the sharp disc if OCCT refuses
        pass
    body = body + disc

    # --- knurled rim: radial notches in the outer band --------------------------
    slot_r, slot_t = spec.knurl_slot_mm
    notch_h = spec.knurl_depth_mm + 1.0
    notch_z = d + 0.5 - notch_h / 2.0
    notches = [
        Rot(0, 0, 360.0 * i / spec.knurl_count)
        * Pos(spec.knurl_radius_mm, 0, notch_z)
        * Box(slot_r, slot_t, notch_h)
        for i in range(spec.knurl_count)
    ]
    body = body - Compound(children=notches)

    # --- VESA 100 x 100 holes, flush in the back plane --------------------------
    for hx, hy in spec.vesa_hole_centers:
        body = body - cyl(
            hx, hy, spec.vesa_hole_dia_mm, d - spec.vesa_hole_depth_mm, d + 2.0
        )

    # --- I/O bay -----------------------------------------------------------------
    bw, bh = spec.bay_size_mm
    bx = spec.bay_center_x_mm
    floor = spec.bay_floor_z_mm
    body = body - Pos(bx, 0, floor) * extrude(
        RectangleRounded(bw, bh, spec.bay_radius_mm), amount=d - floor + 2.5
    )
    for dx, dy, pw, ph in spec.ports:
        z0 = floor - spec.port_depth_mm
        if pw:
            cut = Pos(bx + dx, dy, z0) * extrude(
                RectangleRounded(pw, ph, 1.2 if ph > 4.0 else 0.1), amount=spec.port_depth_mm + 3.0
            )
        else:
            cut = cyl(bx + dx, dy, ph, z0, floor + 2.0)
        body = body - cut

    # --- small recess below the VESA pattern + latch bump at the disc bottom ----
    rw, rh = spec.recess_size_mm
    body = body - Pos(0, spec.recess_center_y_mm, d - spec.recess_depth_mm) * extrude(
        RectangleRounded(rw, rh, spec.recess_radius_mm), amount=spec.recess_depth_mm + 2.0
    )
    lx, ly, lz = spec.latch_bump_size_mm
    body = body + Pos(0, -spec.height_mm / 2.0 + ly / 2.0, spec.front_slab_mm) * Box(
        lx, ly, lz, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

    # --- screen pocket ------------------------------------------------------------
    body = body - _active_area_cut(spec)

    # --- flush red accents: ring groove + emblem pockets ----------------------------
    body = body - Pos(0, 0, d - spec.ring_depth_mm) * extrude(
        _ring_sketch(spec), amount=spec.ring_depth_mm + 1.0
    )
    e_depth = spec.emblem_depth_mm
    for sign in (-1, 1):
        body = body - _emblem_bar(spec, sign, e_depth + 1.0, d + 0.5 - e_depth / 2.0)
    return body


def build_screen(spec: MonitorSpec = SPEC):
    """Active display glass sitting slightly recessed in the screen pocket."""
    z0 = spec.screen_glass_inset_mm
    z1 = spec.screen_pocket_depth_mm
    return Pos(0, spec.screen_center_y_mm, z0) * Box(
        spec.active_width_mm, spec.active_height_mm, z1 - z0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )


def build_accent_ring(spec: MonitorSpec = SPEC):
    """Flush red accent ring; top face is coplanar with the back plane."""
    d = spec.depth_mm
    return Pos(0, 0, d - (spec.ring_depth_mm + 0.5)) * extrude(
        _ring_sketch(spec), amount=spec.ring_depth_mm + 0.5
    )


def build_emblem(spec: MonitorSpec = SPEC):
    """Flush red emblem on the upper rear disc; top face is coplanar with the back plane."""
    d = spec.depth_mm
    e_depth = spec.emblem_depth_mm
    bars = [
        _emblem_bar(spec, -1, e_depth, d - e_depth / 2.0),
        _emblem_bar(spec, 1, e_depth, d - e_depth / 2.0),
    ]
    return bars[0] + bars[1]


def build_head_instances(spec: MonitorSpec = SPEC) -> list[AssemblyInstance]:
    """The four panel-head bodies in the model frame, grouped by viewer node."""
    return [
        AssemblyInstance("shell", NODE_PART_KEY["shell"], "shell", build_shell(spec)),
        AssemblyInstance("screen", NODE_PART_KEY["screen"], "screen", build_screen(spec)),
        AssemblyInstance(
            "accent-ring", NODE_PART_KEY["accent_ring"], "accent_ring", build_accent_ring(spec)
        ),
        AssemblyInstance("emblem", NODE_PART_KEY["emblem"], "emblem", build_emblem(spec)),
    ]


def build_head_assembly(spec: MonitorSpec = SPEC) -> Compound:
    """The complete panel-head reference model as one compound (model frame)."""
    return Compound(
        children=[inst.body for inst in build_head_instances(spec)],
        label="lg-ultragear-27gp83b",
    )


__all__ = [
    "HEAD_NODES",
    "NODE_PART_KEY",
    "build_accent_ring",
    "build_emblem",
    "build_head_assembly",
    "build_head_instances",
    "build_screen",
    "build_shell",
]
