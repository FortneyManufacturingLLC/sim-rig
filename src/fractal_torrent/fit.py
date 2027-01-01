# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Clearance zones and published-spec checks for the Torrent reference model.

:func:`clearance_zones` returns the published component limits (GPU length
with / without the front fans, CPU air-cooler height, ATX PSU bay) as boxes
in the case frame so downstream designs - for example the separate PC rack
structure - can place hardware or checks against them.

:func:`check_torrent` checks the reference model's parameters against
Fractal Design's published figures and reports the derived envelopes that a
downstream design needs (overall case, body without feet / grille, fan stack,
GPU zones).
"""
from __future__ import annotations

from dataclasses import dataclass

from .params import TORRENT, TorrentSpec


@dataclass(frozen=True)
class FitCheck:
    """One pass/fail published-spec check."""

    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class FitReport:
    """Result of checking the Torrent parameters against the published specs."""

    spec_key: str
    checks: tuple[FitCheck, ...]
    envelopes_mm: dict[str, list[float]]
    zones: dict[str, dict]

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
            "zones": self.zones,
        }


def _box_dims(box) -> dict[str, list[float]]:
    (x0, x1), (y0, y1), (z0, z1) = box
    return {"min": [round(v, 3) for v in (x0, y0, z0)], "max": [round(v, 3) for v in (x1, y1, z1)]}


def clearance_zones(spec: TorrentSpec = TORRENT) -> dict[str, dict]:
    """Published Torrent component limits as boxes in the case frame (mm).

    ``gpu_with_front_fans`` is 423 mm long, ``gpu_without_front_fans`` 461 mm;
    the 38 mm difference is the front fan stack. ``cpu_cooler`` reaches
    188 mm from the motherboard surface; ``psu_bay`` is the 150 x 86 x 230 mm
    ATX envelope at the top rear. Frame: X across (0..242), Y front -> rear
    (0..544), Z up from the floor (0..530).
    """
    return {
        "gpu_with_front_fans": {
            "label": f"GPU clearance, front fans fitted ({spec.gpu_max_with_front_fans_mm:g} mm)",
            "length_mm": spec.gpu_max_with_front_fans_mm,
            **_box_dims(spec.gpu_zone_mm(front_fans=True)),
        },
        "gpu_without_front_fans": {
            "label": f"GPU clearance, front fans removed ({spec.gpu_max_mm:g} mm)",
            "length_mm": spec.gpu_max_mm,
            **_box_dims(spec.gpu_zone_mm(front_fans=False)),
        },
        "cpu_cooler": {
            "label": f"CPU air cooler, max height {spec.cpu_cooler_max_mm:g} mm",
            "height_mm": spec.cpu_cooler_max_mm,
            **_box_dims(spec.cpu_cooler_zone_mm()),
        },
        "psu_bay": {
            "label": f"ATX PSU bay, max length {spec.psu_max_mm:g} mm",
            "length_mm": spec.psu_max_mm,
            **_box_dims(spec.psu_box_mm),
        },
    }


def envelopes(spec: TorrentSpec = TORRENT) -> dict[str, list[float]]:
    """Derived envelopes of the reference case in mm (X, Y, Z)."""
    gpu_fans = spec.gpu_zone_mm(front_fans=True)
    return {
        "overall": [spec.width_mm, spec.depth_mm, spec.height_mm],
        "body_without_feet_and_grille": [
            spec.width_mm,
            spec.body_depth_mm,
            spec.body_height_mm,
        ],
        "front_grille_protrusion": [spec.width_mm, spec.front_grille_mm, spec.body_height_mm],
        "feet_height": [spec.width_mm, spec.depth_mm, spec.feet_height_mm],
        "front_fan_stack": [spec.front_fan_size_mm, spec.front_fan_thickness_mm, spec.front_fan_size_mm],
        "gpu_with_front_fans": [
            gpu_fans[0][1] - gpu_fans[0][0],
            gpu_fans[1][1] - gpu_fans[1][0],
            gpu_fans[2][1] - gpu_fans[2][0],
        ],
    }


def _side_panel_check(spec: TorrentSpec) -> FitCheck:
    """Side panels: steel 1.2 mm or tempered glass 4.0 mm, clear of the tray."""
    left_t = spec.panel_thickness_mm(right=False)
    right_t = spec.panel_thickness_mm(right=True)
    left_m = spec.panel_material(right=False)
    right_m = spec.panel_material(right=True)
    glass_ok = all(
        abs(t - spec.glass_panel_mm) < 1e-9
        for m, t in ((left_m, left_t), (right_m, right_t))
        if m == "glass"
    ) and all(
        abs(t - spec.side_panel_mm) < 1e-9
        for m, t in ((left_m, left_t), (right_m, right_t))
        if m == "steel"
    )
    right_inner = spec.width_mm - right_t
    tray_outer = spec.tray_x_mm + spec.tray_mm
    cable_gap = right_inner - tray_outer
    ok = (
        left_m in ("steel", "glass")
        and right_m in ("steel", "glass")
        and glass_ok
        and left_t < spec.width_mm / 2.0
        and right_t < spec.width_mm / 2.0
        and right_inner > tray_outer
        and cable_gap >= 25.0
    )
    return FitCheck(
        "side_panels",
        ok,
        f"left {left_m} {left_t:g} mm, right {right_m} {right_t:g} mm; "
        f"cable gap behind tray {cable_gap:g} mm",
    )


def check_torrent(spec: TorrentSpec = TORRENT) -> FitReport:
    """Check the Torrent parameters against Fractal Design's published specs."""
    zones = clearance_zones(spec)

    gpu_fans = spec.gpu_zone_mm(front_fans=True)
    gpu_free = spec.gpu_zone_mm(front_fans=False)
    gpu_fans_len = gpu_fans[1][1] - gpu_fans[1][0]
    gpu_free_len = gpu_free[1][1] - gpu_free[1][0]

    fan_z0, fan_z1 = spec.front_fan_span_z_mm
    fan_lo, fan_hi = spec.front_fan_y_mm, spec.front_fan_y_mm + spec.front_fan_thickness_mm
    opening_z0 = spec.feet_height_mm + 19.0  # front chassis frame opening
    opening_z1 = spec.height_mm - 18.0

    (px0, px1), (py0, py1), (pz0, pz1) = spec.psu_box_mm
    psu_inside = (
        px0 >= 0.0
        and px1 <= spec.width_mm
        and py0 >= 0.0
        and py1 <= spec.depth_mm
        and pz0 >= spec.feet_height_mm
        and pz1 <= spec.height_mm
    )
    psu_len = py1 - py0

    cooler = spec.cpu_cooler_zone_mm()
    cooler_len = cooler[0][1] - cooler[0][0]

    slot_pitches = [
        a - b for a, b in zip(spec.expansion_slot_zs_mm, spec.expansion_slot_zs_mm[1:])
    ]
    slots_ok = (
        len(spec.expansion_slot_zs_mm) == spec.expansion_slots == 7
        and all(abs(p - 20.32) < 1e-6 for p in slot_pitches)
    )

    checks = (
        FitCheck(
            "envelope",
            (spec.width_mm, spec.depth_mm, spec.height_mm) == (242.0, 544.0, 530.0),
            f"overall {spec.depth_mm:g} x {spec.width_mm:g} x {spec.height_mm:g} mm (L x W x H)",
        ),
        FitCheck(
            "body",
            (spec.body_depth_mm, spec.width_mm, spec.body_height_mm) == (525.0, 242.0, 495.0),
            f"body without feet / front protrusion {spec.body_depth_mm:g} x {spec.width_mm:g} "
            f"x {spec.body_height_mm:g} mm",
        ),
        FitCheck(
            "front_grille",
            abs(spec.front_grille_mm - 19.0) < 1e-9,
            f"front grille protrudes {spec.front_grille_mm:g} mm ahead of the chassis "
            f"({spec.body_depth_mm:g} + {spec.front_grille_mm:g} = {spec.depth_mm:g} mm)",
        ),
        FitCheck(
            "feet",
            abs(spec.feet_height_mm - 35.0) < 1e-9,
            f"feet raise the {spec.body_height_mm:g} mm body by {spec.feet_height_mm:g} mm "
            f"to {spec.height_mm:g} mm",
        ),
        _side_panel_check(spec),
        FitCheck(
            "front_fans",
            spec.front_fan_count == 2
            and fan_lo >= spec.front_grille_mm
            and fan_hi <= gpu_fans[1][0]
            and fan_z0 >= opening_z0
            and fan_z1 <= opening_z1,
            f"{spec.front_fan_count} x {spec.front_fan_size_mm:g} x {spec.front_fan_thickness_mm:g} mm "
            f"fans at Y {fan_lo:g}..{fan_hi:g}, Z {fan_z0:g}..{fan_z1:g} inside the front opening "
            f"Z {opening_z0:g}..{opening_z1:g}",
        ),
        FitCheck(
            "bottom_fans",
            spec.bottom_fan_count == 3
            and spec.bottom_fan_z_mm > spec.feet_height_mm
            and spec.bottom_fan_span_x_mm[0] > 0.0
            and spec.bottom_fan_span_x_mm[1] < spec.width_mm
            and spec.bottom_fan_span_y_mm[0] > spec.front_grille_mm
            and spec.bottom_fan_span_y_mm[1] < spec.depth_mm,
            f"{spec.bottom_fan_count} x {spec.bottom_fan_size_mm:g} x {spec.bottom_fan_thickness_mm:g} mm "
            f"fans inside the case footprint",
        ),
        FitCheck(
            "gpu_clearance",
            abs(gpu_fans_len - spec.gpu_max_with_front_fans_mm) < 1e-6
            and abs(gpu_free_len - spec.gpu_max_mm) < 1e-6
            and abs((spec.gpu_max_mm - spec.gpu_max_with_front_fans_mm) - spec.front_fan_thickness_mm) < 1e-9,
            f"GPU zone {gpu_fans_len:g} mm with front fans / {gpu_free_len:g} mm without; "
            f"difference {spec.gpu_max_mm - spec.gpu_max_with_front_fans_mm:g} mm = fan stack",
        ),
        FitCheck(
            "cpu_cooler",
            abs(cooler_len - spec.cpu_cooler_max_mm) < 1e-9 and cooler[0][0] >= 0.0,
            f"{cooler_len:g} mm cooler zone reaches X {cooler[0][0]:g} mm, inside the "
            f"{spec.width_mm:g} mm case width",
        ),
        FitCheck(
            "psu_bay",
            psu_inside and abs(psu_len - spec.psu_max_mm) < 1e-9,
            f"blank {psu_len:g} mm long ATX bay at X {px0:g}..{px1:g}, Y {py0:g}..{py1:g}, "
            f"Z {pz0:g}..{pz1:g} inside the case envelope",
        ),
        FitCheck(
            "expansion_slots",
            slots_ok,
            f"{spec.expansion_slots} slots on a 20.32 mm pitch",
        ),
        FitCheck(
            "drive_bays",
            spec.drive_bays_35 == 2 and spec.drive_bays_25 == 4,
            f"{spec.drive_bays_35} x 3.5-inch and {spec.drive_bays_25} x 2.5-inch drive mounts",
        ),
    )

    return FitReport(
        spec_key=spec.key,
        checks=checks,
        envelopes_mm=envelopes(spec),
        zones=zones,
    )


__all__ = [
    "FitCheck",
    "FitReport",
    "check_torrent",
    "clearance_zones",
    "envelopes",
]
