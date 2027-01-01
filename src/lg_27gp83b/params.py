# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the LG UltraGear 27GP83B-B reference model depends on.

Units are millimetres. :class:`MonitorSpec` describes the **27GP83B-B**
(Best Buy variant of the 27GP850-B family, same housing and panel, no USB hub,
165 Hz). The model is the **panel head only** - the monitor as it hangs on a
VESA bracket after the LG stand has been unclipped (the stand's quick-release
carriage is not part of the monitor and is not modelled).

Model frame (all models): **+X** right across the panel when seen from
behind, **+Y** up, **+Z** from the front face (0) to the back plane (51.7).
The screen faces -Z; the back of the monitor faces +Z.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MonitorSpec:
    """Dimensions and published data of the LG UltraGear 27GP83B-B panel head."""

    key: str = "lg-27gp83b"
    name: str = "LG UltraGear 27GP83B-B"

    # --- published: without stand (LG 27GP83B-B product page / spec sheet) ---
    width_mm: float = 614.2
    height_mm: float = 364.8
    depth_mm: float = 51.7
    diagonal_in: float = 27.0
    aspect_w: float = 16.0
    aspect_h: float = 9.0
    vesa_pitch_mm: float = 100.0  # VESA 100 x 100

    # --- front: 16:9 active area and bezels ---------------------------------
    chin_mm: float = 20.35  # bottom bezel
    # top bezel = side bezel (three-side symmetric), see the property below

    # --- depth stack --------------------------------------------------------
    front_slab_mm: float = 12.0  # thin panel slab
    disc_dia_mm: float = 356.0  # big round rear disc
    disc_fillet_mm: float = 2.0
    # rear disc runs from front_slab_mm back to depth_mm; its back face is the
    # VESA mounting plane (nothing protrudes behind depth_mm)

    # --- knurled rim (90 radial notches in the outer band) ------------------
    knurl_count: int = 90
    knurl_radius_mm: float = 172.0
    knurl_slot_mm: tuple[float, float] = (17.0, 2.3)  # radial x tangential
    knurl_depth_mm: float = 2.6

    # --- VESA 100 x 100, flush in the back plane ----------------------------
    vesa_hole_dia_mm: float = 4.5  # M4 clearance
    vesa_hole_depth_mm: float = 10.0  # LG: M4 x L10 screws

    # --- I/O bay (right of centre seen from behind), 27GP83B-B port set -----
    bay_center_x_mm: float = 117.0
    bay_size_mm: tuple[float, float] = (60.0, 100.0)
    bay_radius_mm: float = 8.0
    bay_floor_z_mm: float = 31.0
    port_depth_mm: float = 7.0
    # (dx, dy, w, h) in bay-local coords; w == 0 means round of diameter h
    ports: tuple[tuple[float, float, float, float], ...] = (
        (-14.0, 30.0, 14.5, 6.0),  # HDMI 1
        (-14.0, 10.0, 14.5, 6.0),  # HDMI 2
        (-14.0, -12.0, 16.5, 8.0),  # DisplayPort
        (14.0, 22.0, 0.0, 3.5),  # 3.5 mm headphone out
        (14.0, -4.0, 0.0, 7.0),  # DC adapter input
    )

    # --- small details on the back ------------------------------------------
    recess_center_y_mm: float = -112.0
    recess_size_mm: tuple[float, float] = (60.0, 34.0)
    recess_radius_mm: float = 5.0
    recess_depth_mm: float = 2.0
    latch_bump_size_mm: tuple[float, float, float] = (24.0, 8.0, 18.0)  # x, y, z

    # --- flush red accents ---------------------------------------------------
    ring_inner_r_mm: float = 157.0
    ring_outer_r_mm: float = 163.0
    ring_depth_mm: float = 0.7
    emblem_center_y_mm: float = 106.0
    emblem_bar_mm: tuple[float, float] = (46.0, 8.5)  # length x width
    emblem_angle_deg: float = 27.0
    emblem_offset_x_mm: float = 17.5
    emblem_depth_mm: float = 0.6

    # --- screen pocket --------------------------------------------------------
    screen_pocket_clearance_mm: float = 0.3  # per side, pocket vs active area
    screen_pocket_depth_mm: float = 0.4
    screen_glass_thickness_mm: float = 0.25
    screen_glass_inset_mm: float = 0.15  # behind the bezel front face

    # --- provenance -----------------------------------------------------------
    source_url: str = "https://www.lg.com/us/monitors/lg-27gp83b-b-gaming-monitor"
    notes: tuple[str, ...] = field(
        default=(
            "Envelope, screen diagonal and VESA pattern: LG's published 27GP83B-B numbers.",
            "Rear disc, knurled rim, accent radii, bay and port layout: scaled from LG's "
            "official rear/side product renders (27GP83B-B / 27GP850-B share the housing).",
            "Estimated, not vendor CAD: verify clearance-critical details on the real unit.",
        )
    )

    # --- derived -------------------------------------------------------------
    @property
    def diagonal_mm(self) -> float:
        return self.diagonal_in * 25.4

    @property
    def active_width_mm(self) -> float:
        return self.diagonal_mm * self.aspect_w / (self.aspect_w**2 + self.aspect_h**2) ** 0.5

    @property
    def active_height_mm(self) -> float:
        return self.diagonal_mm * self.aspect_h / (self.aspect_w**2 + self.aspect_h**2) ** 0.5

    @property
    def side_bezel_mm(self) -> float:
        return (self.width_mm - self.active_width_mm) / 2.0

    @property
    def top_bezel_mm(self) -> float:
        """Top bezel; the 27GP83B-B is symmetric on three sides."""
        return self.side_bezel_mm

    @property
    def screen_center_y_mm(self) -> float:
        """Screen centre height in the model frame (panel centred on Y = 0)."""
        return -self.height_mm / 2.0 + self.chin_mm + self.active_height_mm / 2.0

    @property
    def vesa_hole_centers(self) -> tuple[tuple[float, float], ...]:
        """(x, y) of the four VESA hole centres, in the model frame."""
        h = self.vesa_pitch_mm / 2.0
        return ((-h, -h), (h, -h), (-h, h), (h, h))


SPEC = MonitorSpec()
