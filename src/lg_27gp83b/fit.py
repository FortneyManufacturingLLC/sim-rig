# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Published-spec checks and datums for the LG UltraGear 27GP83B-B reference model.

:func:`envelopes` exposes the boxes a rig or mount design needs (overall
envelope, active screen area, VESA hole pattern, I/O bay). :func:`check_lg_27gp83b`
checks the built geometry against LG's published figures (no-stand envelope
614.2 x 364.8 x 51.7 mm, 27 in 16:9 panel, VESA 100 x 100 with M4 x L10
screws) and reports the derived datums.
"""
from __future__ import annotations

from dataclasses import dataclass

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT

from .model import build_instances
from .params import SPEC, MonitorSpec


@dataclass(frozen=True)
class FitCheck:
    """One pass/fail published-spec check."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class FitReport:
    """Result of checking the built model against the published specs."""

    spec_key: str
    checks: tuple[FitCheck, ...]
    envelopes_mm: dict
    datums_mm: dict

    @property
    def ok(self) -> bool:
        return all(c.ok for c in self.checks)

    @property
    def errors(self) -> list[FitCheck]:
        return [c for c in self.checks if not c.ok]

    def to_dict(self) -> dict:
        return {
            "case": self.spec_key,
            "ok": self.ok,
            "checks": [{"name": c.name, "ok": c.ok, "detail": c.detail} for c in self.checks],
            "envelopes_mm": self.envelopes_mm,
            "datums_mm": self.datums_mm,
        }


def _state(shape, x: float, y: float, z: float) -> str:
    """Classify a point against a solid: 'in', 'out' or 'on'."""
    clf = BRepClass3d_SolidClassifier(shape.wrapped)
    clf.Perform(gp_Pnt(float(x), float(y), float(z)), 1e-6)
    state = clf.State()
    if state == TopAbs_IN:
        return "in"
    if state == TopAbs_OUT:
        return "out"
    if state == TopAbs_ON:
        return "on"
    return "out"


def _box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> dict:
    return {
        "min": [round(v, 3) for v in (x0, y0, z0)],
        "max": [round(v, 3) for v in (x1, y1, z1)],
    }


def envelopes(spec: MonitorSpec = SPEC) -> dict:
    """Derived boxes in the model frame (X right seen from behind, Y up, Z back)."""
    w, h, d = spec.width_mm, spec.height_mm, spec.depth_mm
    aw, ah = spec.active_width_mm, spec.active_height_mm
    cy = spec.screen_center_y_mm
    bw, bh = spec.bay_size_mm
    bx = spec.bay_center_x_mm
    return {
        "overall": _box(-w / 2.0, w / 2.0, -h / 2.0, h / 2.0, 0.0, d),
        "front_slab": _box(-w / 2.0, w / 2.0, -h / 2.0, h / 2.0, 0.0, spec.front_slab_mm),
        "screen_active": _box(-aw / 2.0, aw / 2.0, cy - ah / 2.0, cy + ah / 2.0, 0.0, 0.0),
        "rear_disc": _box(
            -spec.disc_dia_mm / 2.0, spec.disc_dia_mm / 2.0,
            -spec.disc_dia_mm / 2.0, spec.disc_dia_mm / 2.0,
            spec.front_slab_mm, d,
        ),
        "vesa_pattern": {
            "pitch_mm": spec.vesa_pitch_mm,
            "hole_dia_mm": spec.vesa_hole_dia_mm,
            "hole_depth_mm": spec.vesa_hole_depth_mm,
            "plane_z_mm": d,
            "centres_xy_mm": [[round(x, 3), round(y, 3)] for x, y in spec.vesa_hole_centers],
        },
        "io_bay": _box(bx - bw / 2.0, bx + bw / 2.0, -bh / 2.0, bh / 2.0, spec.bay_floor_z_mm, d),
    }


def _datums(spec: MonitorSpec) -> dict:
    d = spec.depth_mm
    return {
        "frame": "X right (seen from behind), Y up, Z front face (0) -> back plane (depth_mm)",
        "envelope": [spec.width_mm, spec.height_mm, spec.depth_mm],
        "depth_stack_mm": {
            "front_slab": spec.front_slab_mm,
            "rear_disc_back_plane": d,
        },
        "screen_centre_y_mm": round(spec.screen_center_y_mm, 3),
        "bezels_mm": {
            "side": round(spec.side_bezel_mm, 3),
            "top": spec.top_bezel_mm,
            "chin": spec.chin_mm,
        },
        "vesa_back_plane_z_mm": d,
        "io_bay_centre_x_mm": spec.bay_center_x_mm,
    }


def check_lg_27gp83b(spec: MonitorSpec = SPEC, instances=None) -> FitReport:
    """Check the built model against LG's published specifications."""
    insts = instances if instances is not None else build_instances(spec)
    by_group = {inst.group: inst.body for inst in insts}
    shell = by_group["shell"]
    screen = by_group["screen"]
    ring = by_group["accent_ring"]
    emblem = by_group["emblem"]

    checks: list[FitCheck] = []
    w, h, d = spec.width_mm, spec.height_mm, spec.depth_mm

    # --- 1. overall envelope ----------------------------------------------------
    boxes = []
    for sh in (shell, screen, ring, emblem):
        bb = sh.bounding_box()
        boxes.append(((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
    mins = [min(b[0][i] for b in boxes) for i in range(3)]
    maxs = [max(b[1][i] for b in boxes) for i in range(3)]
    size = [maxs[i] - mins[i] for i in range(3)]
    ok = (
        abs(size[0] - w) < 0.01 and abs(size[1] - h) < 0.01 and abs(size[2] - d) < 0.01
        and abs(mins[2]) < 0.01
    )
    checks.append(
        FitCheck(
            "overall_envelope",
            ok,
            f"bbox {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm (published no-stand "
            f"{w} x {h} x {d} mm)",
        )
    )

    # --- 2. flush back plane (nothing protrudes behind depth_mm) ---------------
    tops = {
        "shell": round(shell.bounding_box().max.Z, 3),
        "accent_ring": round(ring.bounding_box().max.Z, 3),
        "emblem": round(emblem.bounding_box().max.Z, 3),
    }
    ok = all(abs(v - d) < 0.01 for v in tops.values()) and abs(maxs[2] - d) < 0.01
    checks.append(
        FitCheck("flush_back_plane", ok, f"max Z per body {tops}; back plane {d} mm")
    )

    # --- 3. VESA 100 x 100 pattern ----------------------------------------------
    centres = spec.vesa_hole_centers
    xs = sorted({c[0] for c in centres})
    ys = sorted({c[1] for c in centres})
    pitch_x, pitch_y = xs[-1] - xs[0], ys[-1] - ys[0]
    ok = len(centres) == 4 and abs(pitch_x - 100.0) < 1e-6 and abs(pitch_y - 100.0) < 1e-6
    checks.append(
        FitCheck(
            "vesa_pattern_100x100",
            ok,
            f"4 holes at ({xs[0]:g}, {ys[0]:g})..({xs[-1]:g}, {ys[-1]:g}) mm, pitch "
            f"{pitch_x:g} x {pitch_y:g} mm",
        )
    )

    # --- 4. VESA holes open at the back plane and 10 mm deep --------------------
    r = spec.vesa_hole_dia_mm / 2.0
    ok = True
    details = []
    for hx, hy in centres:
        s_open = _state(shell, hx, hy, d - 0.2)  # just inside the hole -> void
        s_wall = _state(shell, hx + r + 0.75, hy, d - 0.2)  # material beside the hole
        s_bottom = _state(shell, hx, hy, d - spec.vesa_hole_depth_mm + 0.2)  # void near bottom
        s_below = _state(shell, hx, hy, d - spec.vesa_hole_depth_mm - 0.2)  # material below
        good = s_open == "out" and s_wall == "in" and s_bottom == "out" and s_below == "in"
        ok = ok and good
        details.append(f"({hx:g},{hy:g}): open={s_open}, wall={s_wall}, bottom={s_bottom}, below={s_below}")
    checks.append(
        FitCheck(
            "vesa_holes_flush_10mm_deep",
            ok,
            f"dia {spec.vesa_hole_dia_mm} mm x {spec.vesa_hole_depth_mm} mm deep from z = {d} mm; "
            + "; ".join(details),
        )
    )

    # --- 5. 27 in 16:9 active area ------------------------------------------------
    aw, ah = spec.active_width_mm, spec.active_height_mm
    ratio = aw / ah
    diag = (aw**2 + ah**2) ** 0.5 / 25.4
    ok = abs(ratio - 16.0 / 9.0) < 1e-9 and abs(diag - spec.diagonal_in) < 1e-6
    checks.append(
        FitCheck(
            "screen_27in_16_9",
            ok,
            f"active area {aw:.2f} x {ah:.2f} mm, ratio {ratio:.4f}, diagonal {diag:.2f} in",
        )
    )

    # --- 6. bezel layout --------------------------------------------------------------
    ok = (
        abs(spec.side_bezel_mm - spec.top_bezel_mm) < 0.01
        and abs(spec.chin_mm + ah + spec.top_bezel_mm - h) < 0.02
        and abs(aw + 2.0 * spec.side_bezel_mm - w) < 1e-6
    )
    checks.append(
        FitCheck(
            "bezel_layout",
            ok,
            f"side {spec.side_bezel_mm:.2f}, top {spec.top_bezel_mm:.2f}, chin {spec.chin_mm:.2f} mm",
        )
    )

    # --- 7. screen glass sits centred and recessed in the pocket ------------------------
    sb = screen.bounding_box()
    ok = (
        abs((sb.max.X - sb.min.X) - aw) < 0.01
        and abs((sb.max.Y - sb.min.Y) - ah) < 0.01
        and abs((sb.max.Y + sb.min.Y) / 2.0 - spec.screen_center_y_mm) < 0.01
        and abs(sb.max.Z - spec.screen_pocket_depth_mm) < 0.01
        and abs(sb.min.Z - spec.screen_glass_inset_mm) < 0.01
    )
    checks.append(
        FitCheck(
            "screen_glass_recessed",
            ok,
            f"glass bbox {sb.max.X - sb.min.X:.2f} x {sb.max.Y - sb.min.Y:.2f} mm, centre Y "
            f"{(sb.max.Y + sb.min.Y) / 2.0:.2f}, z {sb.min.Z:.2f}..{sb.max.Z:.2f} mm",
        )
    )

    # --- 8. front slab thickness outside the disc -----------------------------------------
    px = w / 2.0 - 7.0
    s_in = _state(shell, px, 0.0, spec.front_slab_mm - 0.1)
    s_out = _state(shell, px, 0.0, spec.front_slab_mm + 0.1)
    ok = s_in == "in" and s_out == "out"
    checks.append(
        FitCheck(
            "front_slab_thickness",
            ok,
            f"probe at x={px:.1f}: in at z={spec.front_slab_mm - 0.1:.1f} ({s_in}), out at "
            f"z={spec.front_slab_mm + 0.1:.1f} ({s_out}); slab {spec.front_slab_mm} mm",
        )
    )

    return FitReport(
        spec_key=spec.key,
        checks=tuple(checks),
        envelopes_mm=envelopes(spec),
        datums_mm=_datums(spec),
    )


__all__ = ["FitCheck", "FitReport", "check_lg_27gp83b", "envelopes"]
