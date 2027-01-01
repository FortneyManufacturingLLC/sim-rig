# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Published-spec checks, envelopes and datums for the RSL Speedwoofer 10S MKII.

:func:`envelopes` exposes the boxes a furniture / rack / clearance study needs
(published cabinet envelope, actual overall extents with the grille off or on,
grille, port, amplifier controls and the recommended rear wall-clearance zone).
:func:`check_rsl` checks the built geometry against RSL's published figures and
the construction details stated on RSL's product page and owner's manual.
"""
from __future__ import annotations

from dataclasses import dataclass

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN, TopAbs_ON, TopAbs_OUT
from OCP.gp import gp_Pnt

from .model import build_instances
from .params import SPEC, VARIANTS, SpeedwooferSpec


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


def _bounds(instances) -> tuple[list[float], list[float]]:
    boxes = []
    for inst in instances:
        bb = inst.body.bounding_box()
        boxes.append(((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z)))
    mins = [min(b[0][i] for b in boxes) for i in range(3)]
    maxs = [max(b[1][i] for b in boxes) for i in range(3)]
    return mins, maxs


def envelopes(spec: SpeedwooferSpec = SPEC) -> dict:
    """Boxes in the model frame (X right from front, Y rearward, Z up), mm."""
    w, d, h = spec.width_mm, spec.depth_mm, spec.height_mm
    fb = spec.body_bottom_z_mm
    px0, px1 = spec.port_x_range_mm
    pz0, pz1 = spec.port_z_range_mm
    dy0, dy1 = spec.port_duct_y_range_mm
    ax0 = spec.amp_center_x_mm - spec.amp_width_mm / 2.0
    ax1 = spec.amp_center_x_mm + spec.amp_width_mm / 2.0
    az0 = spec.amp_center_z_mm - spec.amp_height_mm / 2.0
    az1 = spec.amp_center_z_mm + spec.amp_height_mm / 2.0
    gx0 = spec.grille_side_margin_mm
    gx1 = w - spec.grille_side_margin_mm
    gzmin = min(spec.grille_bottom_z(gx0), spec.grille_bottom_z(gx1))
    zc = spec.driver_center_z_mm
    r = spec.driver_flange_od_mm / 2.0
    return {
        "published_envelope": _box(0.0, w, 0.0, d, 0.0, h),
        "cabinet_body": _box(0.0, w, 0.0, d, fb, h),
        "overall_no_grille": _box(
            0.0, w, spec.driver_front_y_mm, spec.control_protrusion_mm, 0.0, h
        ),
        "overall_with_grille": _box(
            0.0, w, spec.grille_front_y_mm, spec.control_protrusion_mm, 0.0, h
        ),
        "amp_controls": _box(ax0, ax1, spec.amp_back_y_mm, spec.control_protrusion_mm, az0, az1),
        "port_opening": _box(px0, px1, d - spec.rear_panel_thickness_mm, d, pz0, pz1),
        "port_duct": _box(
            px0 - spec.port_duct_wall_mm, px1 + spec.port_duct_wall_mm,
            dy0, dy1, pz0, pz1 + spec.port_duct_top_mm,
        ),
        "grille": _box(gx0, gx1, spec.grille_front_y_mm, 0.0, gzmin, h - spec.grille_top_margin_mm),
        "driver": {
            "center_xz_mm": [spec.width_mm / 2.0, zc],
            "flange_od_mm": spec.driver_flange_od_mm,
            "bbox": _box(w / 2.0 - r, w / 2.0 + r, spec.driver_front_y_mm, 0.0, zc - r, zc + r),
            "access_front_plane_y_mm": spec.driver_front_y_mm,
        },
        "rear_wall_clearance": _box(
            0.0, w, d, d + spec.rear_wall_clearance_mm, 0.0, h
        ),
    }


def clearance_zones(spec: SpeedwooferSpec = SPEC) -> dict:
    """Named boxes a placement or enclosure design should keep clear (mm)."""
    env = envelopes(spec)
    return {
        "overall_no_grille": env["overall_no_grille"],
        "overall_with_grille": env["overall_with_grille"],
        "published_envelope": env["published_envelope"],
        "port_opening": env["port_opening"],
        "amp_controls": env["amp_controls"],
        "rear_wall_clearance": env["rear_wall_clearance"],
        "rear_wall_clearance_mm": round(spec.rear_wall_clearance_mm, 2),
    }


def _datums(spec: SpeedwooferSpec) -> dict:
    return {
        "frame": "+X right seen from front, +Y rearward, +Z up; mm",
        "published_envelope_wdh_mm": [spec.width_mm, spec.depth_mm, spec.height_mm],
        "published_envelope_in": [15.0, 15.75, 15.5],
        "weight_lb": spec.weight_lb,
        "feet": {
            "count": len(spec.foot_centers_mm),
            "height_mm": spec.feet_height_mm,
            "diameter_mm": spec.foot_dia_mm,
            "centers_xy_mm": [[x, y] for x, y in spec.foot_centers_mm],
        },
        "panel_thickness_mm": {
            "front_baffle_in": 1.0,
            "front_baffle": spec.baffle_thickness_mm,
            "mdf_panels_in": 0.75,
            "mdf_panels": spec.panel_thickness_mm,
            "rear_panel": spec.rear_panel_thickness_mm,
        },
        "driver": {
            "nominal_in": spec.woofer_nominal_in,
            "nominal_mm": spec.woofer_nominal_mm,
            "center_x_mm": spec.width_mm / 2.0,
            "center_z_mm": spec.driver_center_z_mm,
            "cutout_mm": spec.driver_hole_dia_mm,
            "flange_od_mm": spec.driver_flange_od_mm,
            "surround_od_mm": 2.0 * (spec.driver_surround_major_r_mm + spec.driver_surround_tube_r_mm),
            "dustcap_base_mm": spec.driver_dustcap_dia_mm,
            "bolt_circle_mm": spec.driver_bolt_circle_dia_mm,
            "screw_count": spec.driver_screw_count,
            "frontmost_y_mm": spec.driver_front_y_mm,
        },
        "grille": {
            "type": "removable full-baffle cloth grille",
            "depth_mm": spec.grille_depth_mm,
            "front_y_mm": spec.grille_front_y_mm,
            "cavity_front_y_mm": spec.grille_skin_back_y_mm,
            "driver_clearance_mm": round(spec.driver_front_y_mm - spec.grille_skin_back_y_mm, 3),
        },
        "port": {
            "type": "rear-vented Compression Guide slot",
            "x_range_mm": [round(v, 3) for v in spec.port_x_range_mm],
            "z_range_mm": [round(v, 3) for v in spec.port_z_range_mm],
            "width_mm": spec.port_width_mm,
            "height_mm": spec.port_height_mm,
            "corner_radius_mm": spec.port_radius_mm,
            "duct_length_mm": spec.port_duct_length_mm,
            "duct_y_range_mm": [round(v, 3) for v in spec.port_duct_y_range_mm],
        },
        "amplifier": {
            "model": "XDR-400W (Extended Dynamic Range DSP amplifier)",
            "rms_w": spec.amp_rms_w,
            "peak_w": spec.amp_peak_w,
            "plate_width_mm": spec.amp_width_mm,
            "plate_height_mm": spec.amp_height_mm,
            "center_z_mm": spec.amp_center_z_mm,
            "face_y_mm": spec.amp_face_y_mm,
            "control_protrusion_y_mm": spec.control_protrusion_mm,
            "controls_beyond_rear_panel_mm": round(spec.control_protrusion_mm - spec.depth_mm, 3),
            "knobs": ["volume", "crossover 40-200 Hz", "phase 0-180 deg"],
            "binding_posts": 4,
            "rca_jacks": 4,
            "rockers_and_toggles": ["power rocker", "auto power toggle", "LFE/Music slide switch"],
        },
        "crossover_hz": list(spec.crossover_hz),
        "frequency_response_hz": list(spec.frequency_response_hz),
        "room_gain_response_hz": list(spec.room_gain_response_hz),
        "rear_wall_clearance_mm": round(spec.rear_wall_clearance_mm, 2),
        "finishes": {key: {"name": v.name, "cabinet_hex": v.cabinet_hex, "grille_hex": v.grille_hex} for key, v in VARIANTS.items()},
    }


def check_rsl(spec: SpeedwooferSpec = SPEC, instances=None) -> FitReport:
    """Check the built model against RSL's published 10S MKII specifications."""
    insts = instances if instances is not None else build_instances(spec, include_grille=True)
    by_group: dict[str, list] = {}
    for inst in insts:
        by_group.setdefault(inst.group, []).append(inst)
    base = [i for i in insts if i.group != "grille"]
    grille_insts = by_group.get("grille", [])
    checks: list[FitCheck] = []

    # --- 1. published envelope without grille / driver / control protrusions ---
    core = [
        i for i in base
        if i.group in ("cabinet", "rear_panel", "feet", "port", "brace")
        or i.part_key == "front-baffle"
    ]
    mins, maxs = _bounds(core)
    size = [maxs[i] - mins[i] for i in range(3)]
    ok = (
        abs(mins[0]) < 0.02 and abs(mins[2]) < 0.02
        and abs(size[0] - spec.width_mm) < 0.02
        and abs(size[1] - spec.depth_mm) < 0.02
        and abs(size[2] - spec.height_mm) < 0.02
    )
    checks.append(FitCheck(
        "published_envelope_15x15.75x15.5in", ok,
        f"cabinet + feet bbox {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm "
        f"(published W 15 in = {spec.width_mm} x D 15-3/4 in = {spec.depth_mm} x H 15-1/2 in = {spec.height_mm})",
    ))

    # --- 2. inch conversion -----------------------------------------------------
    ok = (
        abs(spec.width_mm - 15.0 * 25.4) < 0.02
        and abs(spec.depth_mm - 15.75 * 25.4) < 0.02
        and abs(spec.height_mm - 15.5 * 25.4) < 0.02
    )
    checks.append(FitCheck(
        "published_inch_dimensions", ok,
        f"15 in = 381.0, 15.75 in = 400.05, 15.5 in = 393.7 mm; model "
        f"{spec.width_mm} x {spec.depth_mm} x {spec.height_mm} mm",
    ))

    # --- 3. feet raise the cabinet to 15.5 in -----------------------------------
    fmin, fmax = _bounds(by_group["feet"])
    cmin, cmax = _bounds(by_group["cabinet"])
    ok = (
        len(by_group["feet"]) == 4
        and abs(fmin[2]) < 0.01 and abs(fmax[2] - spec.feet_height_mm) < 0.01
        and abs(cmin[2] - spec.feet_height_mm) < 0.01
        and abs(cmax[2] - spec.height_mm) < 0.01
        and abs((cmax[2] - cmin[2]) - spec.body_height_mm) < 0.01
    )
    checks.append(FitCheck(
        "four_feet_and_body_height", ok,
        f"4 feet Z {fmin[2]:.1f}..{fmax[2]:.1f} mm; cabinet body Z {cmin[2]:.1f}..{cmax[2]:.1f} mm "
        f"({cmax[2] - cmin[2]:.1f} mm); overall {fmax[2] - fmin[2]:.0f} mm with feet",
    ))

    # --- 4. 1 in laminated front baffle ----------------------------------------
    baffle = by_group["front_baffle"][0].body
    bx, bz = 30.0, 300.0
    probes = {
        "front_out": _state(baffle, bx, -0.25, bz),
        "inside_front": _state(baffle, bx, 0.25, bz),
        "inside_back": _state(baffle, bx, spec.baffle_thickness_mm - 0.25, bz),
        "behind_out": _state(baffle, bx, spec.baffle_thickness_mm + 0.25, bz),
    }
    ok = probes == {"front_out": "out", "inside_front": "in", "inside_back": "in", "behind_out": "out"}
    checks.append(FitCheck(
        "front_baffle_1in_25.4mm", ok,
        f"probes at X={bx}, Z={bz}: {probes}; published laminated 1 in front baffle",
    ))

    # --- 5. 3/4 in MDF panels ---------------------------------------------------
    cabinet = by_group["cabinet"][0].body
    rear_panel = by_group["rear_panel"][0].body
    t = spec.panel_thickness_mm
    rt = spec.rear_panel_thickness_mm
    d = spec.depth_mm
    cx = spec.width_mm / 2.0
    side_in = _state(cabinet, t / 2.0, 100.0, 300.0)
    side_out = _state(cabinet, t + 0.3, 100.0, 300.0)
    top_in = _state(cabinet, cx, 100.0, spec.height_mm - t / 2.0)
    top_out = _state(cabinet, cx, 100.0, spec.height_mm - t - 0.3)
    rear_in = _state(rear_panel, cx, d - rt / 2.0, 350.0)
    rear_front_out = _state(rear_panel, cx, d - rt - 0.3, 350.0)
    ok = (
        side_in == "in" and side_out == "out"
        and top_in == "in" and top_out == "out"
        and rear_in == "in" and rear_front_out == "out"
        and abs(t - 0.75 * 25.4) < 0.01 and abs(rt - 0.75 * 25.4) < 0.01
    )
    checks.append(FitCheck(
        "mdf_panels_3_4in_19.05mm", ok,
        f"3/4 in MDF panels: side in/out={side_in}/{side_out}, top={top_in}/{top_out}, "
        f"rear={rear_in}/{rear_front_out} (thickness {t} / {rt} mm)",
    ))

    # --- 6. 10 in woofer opening and mounting ----------------------------------
    rx, rz = cx, spec.driver_center_z_mm
    hole_center = _state(baffle, rx, spec.baffle_thickness_mm / 2.0, rz)
    ring_point = _state(baffle, rx, spec.baffle_thickness_mm / 2.0, rz + spec.driver_hole_dia_mm / 2.0 + 5.0)
    nominal = spec.woofer_nominal_mm
    ok = (
        hole_center == "out" and ring_point == "in"
        and spec.driver_hole_dia_mm < nominal < spec.driver_flange_od_mm
        and abs(nominal - 254.0) < 0.01
    )
    checks.append(FitCheck(
        "woofer_10in_cutout_and_flange", ok,
        f"10 in nominal = {nominal:.1f} mm; baffle cut-out {spec.driver_hole_dia_mm} mm "
        f"(centre {hole_center}, wall {ring_point}); flange OD {spec.driver_flange_od_mm} mm",
    ))

    # --- 7. driver assembly parts ------------------------------------------------
    keys = [i.part_key for i in insts if i.group == "woofer"]
    counts = {k: keys.count(k) for k in ("driver-frame", "driver-basket", "driver-motor", "driver-surround", "driver-cone", "driver-dustcap", "driver-screw", "driver-badge")}
    ok = (
        counts["driver-screw"] == 8
        and all(counts[k] == 1 for k in ("driver-frame", "driver-basket", "driver-motor", "driver-surround", "driver-cone", "driver-dustcap", "driver-badge"))
        and abs(2.0 * (spec.driver_surround_major_r_mm + spec.driver_surround_tube_r_mm) - 227.0) < 0.01
    )
    checks.append(FitCheck(
        "driver_assembly_complete", ok,
        f"cast-frame 10 in driver: {counts}; surround OD 227 mm, dust cap 106 mm",
    ))

    # --- 8. rear slot port and duct ----------------------------------------------
    pz0, pz1 = spec.port_z_range_mm
    px0, px1 = spec.port_x_range_mm
    pzc = spec.port_center_z_mm
    ymid_panel = d - rt / 2.0
    slot_probes = {
        "centre": _state(rear_panel, cx, ymid_panel, pzc),
        "top_edge": _state(rear_panel, cx, ymid_panel, pz1 - 3.0),
        "above": _state(rear_panel, cx, ymid_panel, pz1 + 4.0),
        "left_edge": _state(rear_panel, px0 + 3.0, ymid_panel, pzc),
        "left_wall": _state(rear_panel, px0 - 3.0, ymid_panel, pzc),
        "right_edge": _state(rear_panel, px1 - 3.0, ymid_panel, pzc),
        "right_wall": _state(rear_panel, px1 + 3.0, ymid_panel, pzc),
    }
    duct = by_group["port"][0].body
    dy0, dy1 = spec.port_duct_y_range_mm
    ymid_duct = (dy0 + dy1) / 2.0
    duct_probes = {
        "channel": _state(duct, cx, ymid_duct, pzc),
        "tunnel_ceiling": _state(duct, cx, ymid_duct, pz1 + spec.port_duct_top_mm / 2.0),
        "left_wall": _state(duct, px0 - spec.port_duct_wall_mm / 2.0, ymid_duct, pzc),
        "right_wall": _state(duct, px1 + spec.port_duct_wall_mm / 2.0, ymid_duct, pzc),
    }
    ok = (
        slot_probes["centre"] == "out" and slot_probes["top_edge"] == "out"
        and slot_probes["above"] == "in" and slot_probes["left_edge"] == "out"
        and slot_probes["left_wall"] == "in" and slot_probes["right_edge"] == "out"
        and slot_probes["right_wall"] == "in"
        and duct_probes == {"channel": "out", "tunnel_ceiling": "in", "left_wall": "in", "right_wall": "in"}
        and abs((px1 - px0) - spec.port_width_mm) < 0.01
        and abs((pz1 - pz0) - spec.port_height_mm) < 0.01
    )
    checks.append(FitCheck(
        "rear_slot_port_and_duct", ok,
        f"slot {spec.port_width_mm:.0f} x {spec.port_height_mm:.0f} mm at Z {pz0:.1f}..{pz1:.1f}; "
        f"panel probes {slot_probes}; duct probes {duct_probes}; duct length {spec.port_duct_length_mm:.0f} mm",
    ))

    # --- 9. amplifier plate, controls and counts ---------------------------------
    amp = [i for i in insts if i.group == "amplifier"]
    amin, amax = _bounds(amp)
    akeys = [i.part_key for i in amp]
    acount = {k: akeys.count(k) for k in (
        "amp-plate", "amp-knob", "amp-binding-red", "amp-binding-black", "amp-binding-gold",
        "amp-rca-white", "amp-rca-red", "amp-rca-gold", "amp-toggle-base", "amp-toggle-lever",
    )}
    ok = (
        abs((amax[0] - amin[0]) - spec.amp_width_mm) < 0.02
        and abs((amax[2] - amin[2]) - spec.amp_height_mm) < 0.02
        and abs(amax[1] - spec.control_protrusion_mm) < 0.02
        and abs(amin[1] - spec.amp_back_y_mm) < 0.02
        and acount["amp-plate"] == 1 and acount["amp-knob"] == 3
        and acount["amp-binding-red"] == 2 and acount["amp-binding-black"] == 2
        and acount["amp-binding-gold"] == 4
        and acount["amp-rca-white"] == 2 and acount["amp-rca-red"] == 2 and acount["amp-rca-gold"] == 4
        and acount["amp-toggle-base"] == 1 and acount["amp-toggle-lever"] == 1
        and abs((spec.control_protrusion_mm - d) - 17.4) < 0.02
    )
    checks.append(FitCheck(
        "xdr_400w_amp_plate_and_controls", ok,
        f"plate {spec.amp_width_mm:.0f} x {spec.amp_height_mm:.0f} mm, bbox Y {amin[1]:.2f}..{amax[1]:.2f} mm "
        f"(rear panel at {d:.2f}, controls add {spec.control_protrusion_mm - d:.1f} mm); counts {acount}",
    ))

    # --- 10. grille fits over the driver without touching it ---------------------
    if grille_insts:
        gmin, gmax = _bounds(grille_insts)
        clear = spec.driver_front_y_mm - spec.grille_skin_back_y_mm
        ok = (
            abs(gmin[1] - spec.grille_front_y_mm) < 0.02
            and abs(gmax[1]) < 0.02
            and gmin[0] >= spec.grille_side_margin_mm - 0.02
            and gmax[0] <= spec.width_mm - spec.grille_side_margin_mm + 0.02
            and gmax[2] <= spec.height_mm - spec.grille_top_margin_mm + 0.02
            and clear > 2.0
        )
        checks.append(FitCheck(
            "grille_clears_driver_and_fits_baffle", ok,
            f"grille bbox X {gmin[0]:.1f}..{gmax[0]:.1f}, Y {gmin[1]:.1f}..{gmax[1]:.1f}, "
            f"Z {gmin[2]:.1f}..{gmax[2]:.1f}; driver front Y {spec.driver_front_y_mm:.1f}, "
            f"grille cavity front Y {spec.grille_skin_back_y_mm:.1f} -> {clear:.1f} mm clearance",
        ))
    else:
        checks.append(FitCheck("grille_clears_driver_and_fits_baffle", False, "no grille instances built"))

    # --- 11. actual overall extents ---------------------------------------------
    bmin, bmax = _bounds(base)
    allmin, allmax = _bounds(insts)
    base_depth = bmax[1] - bmin[1]
    all_depth = allmax[1] - allmin[1]
    ok = (
        abs((bmax[0] - bmin[0]) - spec.width_mm) < 0.02
        and abs((bmax[2] - bmin[2]) - spec.height_mm) < 0.02
        and abs(base_depth - spec.overall_depth_without_grille_mm) < 0.05
        and abs(all_depth - spec.overall_depth_with_grille_mm) < 0.05
        and abs(bmin[1] - spec.driver_front_y_mm) < 0.02
        and abs(allmin[1] - spec.grille_front_y_mm) < 0.02
        and abs(bmax[1] - spec.control_protrusion_mm) < 0.02
    )
    checks.append(FitCheck(
        "overall_extents_with_controls", ok,
        f"actual W x D x H: no grille {bmax[0]-bmin[0]:.2f} x {base_depth:.2f} x {bmax[2]-bmin[2]:.2f} mm "
        f"(Y {bmin[1]:.1f}..{bmax[1]:.2f}); with grille depth {all_depth:.2f} mm (Y {allmin[1]:.1f}..{allmax[1]:.2f})",
    ))

    # --- 12. rear product label --------------------------------------------------
    lmin, lmax = _bounds(by_group["rear_label"])
    w, h = spec.label_size_mm
    ok = (
        abs((lmax[0] - lmin[0]) - w) < 0.02
        and abs((lmax[2] - lmin[2]) - h) < 0.02
        and lmin[1] >= d - 0.01
        and lmax[1] <= spec.amp_face_y_mm
    )
    checks.append(FitCheck(
        "rear_product_label", ok,
        f"label bbox {lmax[0]-lmin[0]:.1f} x {lmax[2]-lmin[2]:.1f} mm, Y {lmin[1]:.2f}..{lmax[1]:.2f} "
        f"(rear panel {d:.2f}, amp face {spec.amp_face_y_mm:.2f})",
    ))

    # --- 13. published electrical / response data present ------------------------
    ok = (
        spec.amp_rms_w == 400 and spec.amp_peak_w == 1020
        and spec.crossover_hz == (40.0, 200.0)
        and spec.frequency_response_hz == (22.0, 200.0)
        and abs(spec.weight_lb - 40.6) < 0.01
        and abs(spec.rear_wall_clearance_in - 5.0) < 0.01
    )
    checks.append(FitCheck(
        "published_specs_recorded", ok,
        f"400 W RMS / 1020 W peak, crossover 40-200 Hz, 22-200 Hz (+/-3 dB LFE anechoic), "
        f"40.6 lb, 5 in recommended rear clearance",
    ))

    return FitReport(
        spec_key=spec.key,
        checks=tuple(checks),
        envelopes_mm=envelopes(spec),
        datums_mm=_datums(spec),
    )


__all__ = ["FitCheck", "FitReport", "check_rsl", "clearance_zones", "envelopes"]
