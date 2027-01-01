# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the RSL Speedwoofer 10S MKII reference model depends on.

Units are millimetres.  :class:`SpeedwooferSpec` describes the **10S MKII**
with its removable grille off; :data:`VARIANTS` holds the two factory finishes
(black / white) which share the same geometry and differ only in materials.

Model frame (all models): **+X** right across the front as seen from the
audience, **+Y** rearward (front baffle face at Y = 0, rear panel at
Y = ``depth_mm``), **+Z** up from the floor (feet underside at Z = 0, cabinet
top at Z = ``height_mm``).  The driver faces -Y; the amplifier plate faces +Y.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FinishSpec:
    """One factory colourway.  Geometry is identical; only materials change."""

    key: str
    name: str
    cabinet_color: str
    grille_color: str
    plinth_color: str
    logo_color: str
    cabinet_hex: str
    grille_hex: str
    plinth_hex: str
    logo_hex: str


@dataclass(frozen=True)
class SpeedwooferSpec:
    """Dimensions and published data of the RSL Speedwoofer 10S MKII."""

    key: str = "rsl-speedwoofer-10s-mkii"
    name: str = "RSL Speedwoofer 10S MKII"

    # --- published (RSL product page / owner's manual, 2026) ------------------
    width_mm: float = 381.0          # 15"
    depth_mm: float = 400.05         # 15-3/4" (cabinet, grille off)
    height_mm: float = 393.7         # 15-1/2" (with feet)
    weight_lb: float = 40.6
    woofer_nominal_in: float = 10.0
    amp_rms_w: int = 400
    amp_peak_w: int = 1020
    crossover_hz: tuple[float, float] = (40.0, 200.0)
    frequency_response_hz: tuple[float, float] = (22.0, 200.0)  # LFE mode anechoic
    room_gain_response_hz: tuple[float, float] = (18.0, 200.0)
    rear_wall_clearance_in: float = 5.0  # RSL: 4-5 in is enough for the slot port

    # --- cabinet / feet -------------------------------------------------------
    feet_height_mm: float = 22.0
    foot_dia_mm: float = 48.0
    foot_waist_dia_mm: float = 41.0
    foot_centers_mm: tuple[tuple[float, float], ...] = (
        (48.0, 60.0),
        (333.0, 60.0),
        (48.0, 340.05),
        (333.0, 340.05),
    )
    baffle_thickness_mm: float = 25.4        # 1" laminated MDF front baffle
    panel_thickness_mm: float = 19.05        # 3/4" MDF side / top / bottom panels
    rear_panel_thickness_mm: float = 19.05   # 3/4" MDF rear panel
    cabinet_corner_radius_mm: float = 1.5

    # --- front baffle details -------------------------------------------------
    baffle_corner_radius_mm: float = 2.0
    baffle_plug_dia_mm: float = 16.5
    baffle_plug_height_mm: float = 1.0
    baffle_plug_positions_mm: tuple[tuple[float, float], ...] = (
        (42.0, 352.0),
        (339.0, 352.0),
        (42.0, 102.0),
        (339.0, 102.0),
    )

    # --- high-gloss lower plinth ------------------------------------------------
    plinth_protrusion_mm: float = 3.0
    plinth_edge_z_mm: float = 58.0
    plinth_apex_z_mm: float = 66.0
    plinth_corner_radius_mm: float = 2.5
    logo_center_x_mm: float = 202.0
    logo_center_z_mm: float = 43.0
    logo_height_mm: float = 9.0
    logo_thickness_mm: float = 0.35
    logo_icon_gap_mm: float = 4.0

    # --- 10" woofer -------------------------------------------------------------
    driver_center_z_mm: float = 207.0
    driver_hole_dia_mm: float = 242.0
    driver_flange_od_mm: float = 262.0
    driver_flange_id_mm: float = 222.0
    driver_flange_front_y_mm: float = -8.5
    driver_bolt_circle_dia_mm: float = 247.0
    driver_screw_count: int = 8
    driver_screw_dia_mm: float = 6.0
    driver_screw_height_mm: float = 1.2
    driver_surround_major_r_mm: float = 102.0
    driver_surround_tube_r_mm: float = 11.5
    driver_surround_center_y_mm: float = -12.5
    driver_cone_outer_r_mm: float = 91.0
    driver_cone_inner_r_mm: float = 56.0
    driver_cone_outer_y_mm: float = -12.5
    driver_cone_inner_y_mm: float = 2.0
    driver_dustcap_dia_mm: float = 106.0
    driver_dustcap_height_mm: float = 15.0
    driver_dustcap_base_y_mm: float = 3.0
    driver_basket_od_mm: float = 236.0
    driver_basket_id_mm: float = 214.0
    driver_basket_y_mm: tuple[float, float] = (0.0, 26.0)
    driver_motor_dia_mm: float = 126.0
    driver_motor_y_mm: tuple[float, float] = (26.0, 78.0)
    driver_badge_size_mm: tuple[float, float] = (24.0, 9.0)
    driver_badge_thickness_mm: float = 1.4

    # --- removable full-baffle cloth grille -------------------------------------
    grille_depth_mm: float = 30.0
    grille_skin_mm: float = 2.8
    grille_wall_mm: float = 9.0
    grille_side_margin_mm: float = 4.5
    grille_top_margin_mm: float = 4.5
    grille_bottom_gap_mm: float = 3.0
    grille_corner_r_mm: float = 10.0

    # --- rear slot port ----------------------------------------------------------
    port_width_mm: float = 300.0
    port_height_mm: float = 24.0
    port_bottom_z_mm: float = 41.05   # feet + bottom panel thickness
    port_radius_mm: float = 8.0
    port_duct_length_mm: float = 90.0
    port_duct_wall_mm: float = 10.0
    port_duct_top_mm: float = 16.0

    # --- XDR-400W amplifier plate ------------------------------------------------
    amp_center_z_mm: float = 206.0
    amp_width_mm: float = 242.0
    amp_height_mm: float = 188.0
    amp_recess_mm: float = 2.2
    amp_proud_mm: float = 0.8
    amp_corner_radius_mm: float = 3.0
    amp_screw_inset_mm: float = 9.0
    amp_screw_dia_mm: float = 5.5
    amp_screw_height_mm: float = 0.9
    amp_knob_flange_dia_mm: float = 17.0
    amp_knob_dia_mm: float = 15.0
    amp_knob_length_mm: float = 11.0
    amp_knob_angles_deg: tuple[float, ...] = (235.0, 235.0, 235.0)
    amp_knob_positions_mm: tuple[tuple[float, float], ...] = (
        (68.0, 38.5),   # volume
        (68.0, 18.5),   # crossover 40-200 Hz
        (68.0, -2.5),   # phase 0-180 deg
    )
    amp_binding_positions_mm: tuple[tuple[float, float, str], ...] = (
        (10.5, -38.0, "red"),
        (32.5, -38.0, "red"),
        (10.5, -57.5, "black"),
        (32.5, -57.5, "black"),
    )
    amp_binding_length_mm: float = 16.0
    amp_rca_positions_mm: tuple[tuple[float, float, str], ...] = (
        (62.5, -39.5, "white"),   # LFE IN
        (76.0, -39.5, "red"),     # LINE IN right
        (62.5, -55.5, "white"),   # LINE OUT left
        (76.0, -55.5, "red"),     # LINE OUT right
    )
    amp_rca_protrusion_mm: float = 9.5
    amp_led_uv_mm: tuple[float, float] = (66.0, 73.0)
    amp_wireless_button_uv_mm: tuple[float, float] = (66.5, 59.0)
    amp_lfe_switch_uv_mm: tuple[float, float] = (25.5, -4.0)
    amp_auto_toggle_uv_mm: tuple[float, float] = (67.8, -22.5)
    amp_ground_screw_uv_mm: tuple[float, float] = (-10.7, -46.4)
    amp_rocker_uv_mm: tuple[float, float] = (-31.3, -45.4)
    amp_fuse_uv_mm: tuple[float, float] = (-51.4, -51.3)
    amp_inlet_uv_mm: tuple[float, float] = (-86.3, -52.0)

    # --- rear product label ------------------------------------------------------
    label_center_z_mm: float = 89.4
    label_size_mm: tuple[float, float] = (62.0, 41.8)
    label_thickness_mm: float = 0.35

    # --- provenance ---------------------------------------------------------------
    source_url: str = "https://rslspeakers.com/products/rsl-speedwoofer-10s-mkii"
    notes: tuple[str, ...] = field(
        default=(
            "Envelope, weight, driver size, amplifier ratings and finish options: RSL's "
            "published 10S MKII product page and owner's manual.",
            "Baffle 1 in / panels 3/4 in, rear-vented slot port and XDR-400W control layout: "
            "RSL product copy, owner's manual and official product photography.",
            "Exact trim radii, driver profile and control positions are this repository's "
            "reconstruction, not vendor CAD. Verify clearance-critical details on the real unit.",
        )
    )

    # --- derived -------------------------------------------------------------------
    @property
    def feet_centers(self) -> tuple[tuple[float, float], ...]:
        return self.foot_centers_mm

    @property
    def body_bottom_z_mm(self) -> float:
        return self.feet_height_mm

    @property
    def body_height_mm(self) -> float:
        return self.height_mm - self.feet_height_mm

    @property
    def body_center_z_mm(self) -> float:
        return (self.height_mm + self.feet_height_mm) / 2.0

    @property
    def baffle_center_z_mm(self) -> float:
        return (self.height_mm + self.plinth_apex_z_mm) / 2.0

    @property
    def woofer_nominal_mm(self) -> float:
        return self.woofer_nominal_in * 25.4

    @property
    def rear_wall_clearance_mm(self) -> float:
        return self.rear_wall_clearance_in * 25.4

    @property
    def port_x_range_mm(self) -> tuple[float, float]:
        return (self.width_mm / 2.0 - self.port_width_mm / 2.0,
                self.width_mm / 2.0 + self.port_width_mm / 2.0)

    @property
    def port_z_range_mm(self) -> tuple[float, float]:
        return (self.port_bottom_z_mm, self.port_bottom_z_mm + self.port_height_mm)

    @property
    def port_center_z_mm(self) -> float:
        return self.port_bottom_z_mm + self.port_height_mm / 2.0

    @property
    def port_duct_y_range_mm(self) -> tuple[float, float]:
        y1 = self.depth_mm - self.rear_panel_thickness_mm
        return (y1 - self.port_duct_length_mm, y1)

    @property
    def grille_front_y_mm(self) -> float:
        return -self.grille_depth_mm

    @property
    def grille_skin_back_y_mm(self) -> float:
        return -self.grille_depth_mm + self.grille_skin_mm

    @property
    def amp_face_y_mm(self) -> float:
        return self.depth_mm + self.amp_proud_mm

    @property
    def amp_back_y_mm(self) -> float:
        return self.depth_mm - self.amp_recess_mm

    @property
    def amp_center_x_mm(self) -> float:
        return self.width_mm / 2.0

    @property
    def amp_pocket_size_mm(self) -> tuple[float, float]:
        return (self.amp_width_mm + 0.6, self.amp_height_mm + 0.6)

    @property
    def control_protrusion_mm(self) -> float:
        """Farthest rearward point of the amp controls, measured from Y = 0."""
        return self.amp_face_y_mm + self.amp_binding_length_mm + 0.6

    @property
    def overall_depth_without_grille_mm(self) -> float:
        """Front of driver surround (Y < 0) to the tips of the binding posts."""
        return self.control_protrusion_mm - self.driver_front_y_mm

    @property
    def overall_depth_with_grille_mm(self) -> float:
        return self.control_protrusion_mm - self.grille_front_y_mm

    @property
    def driver_front_y_mm(self) -> float:
        """Most forward point of the driver (outer edge of the rubber surround)."""
        return self.driver_surround_center_y_mm - self.driver_surround_tube_r_mm

    @property
    def plinth_arc_radius_mm(self) -> float:
        """Radius of the circular arc forming the plinth top / grille bottom."""
        half = self.width_mm / 2.0
        rise = self.plinth_apex_z_mm - self.plinth_edge_z_mm
        return (half * half + rise * rise) / (2.0 * rise)

    @property
    def plinth_arc_center_z_mm(self) -> float:
        return self.plinth_apex_z_mm - self.plinth_arc_radius_mm

    def plinth_top_z(self, x: float) -> float:
        """Top edge of the high-gloss plinth at X = ``x`` (circular arc)."""
        dx = x - self.width_mm / 2.0
        r = self.plinth_arc_radius_mm
        return self.plinth_arc_center_z_mm + (r * r - dx * dx) ** 0.5

    def grille_bottom_z(self, x: float) -> float:
        """Curved bottom edge of the grille at X = ``x`` (plinth arc + gap)."""
        dx = x - self.width_mm / 2.0
        r = self.plinth_arc_radius_mm + self.grille_bottom_gap_mm
        return self.plinth_arc_center_z_mm + (r * r - dx * dx) ** 0.5


SPEC = SpeedwooferSpec()

#: Factory colourways.  Geometry and part keys are identical for both.
VARIANTS: dict[str, FinishSpec] = {
    "black": FinishSpec(
        key="black",
        name="Black - black grille",
        cabinet_color="black textured vinyl",
        grille_color="black cloth",
        plinth_color="piano black gloss",
        logo_color="silver gray",
        cabinet_hex="#1b1c1f",
        grille_hex="#151618",
        plinth_hex="#0c0c0e",
        logo_hex="#8a8d91",
    ),
    "white": FinishSpec(
        key="white",
        name="White - heather gray grille",
        cabinet_color="white textured vinyl",
        grille_color="heather gray cloth",
        plinth_color="piano white gloss",
        logo_color="gray",
        cabinet_hex="#e8e6e1",
        grille_hex="#9a9c9e",
        plinth_hex="#f2f1ed",
        logo_hex="#6c6e72",
    ),
}

DEFAULT_FINISH = "black"


__all__ = [
    "DEFAULT_FINISH",
    "FinishSpec",
    "SPEC",
    "SpeedwooferSpec",
    "VARIANTS",
]
