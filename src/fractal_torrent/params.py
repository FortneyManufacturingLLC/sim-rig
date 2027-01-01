# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Every dimension the Fractal Design Torrent reference model depends on.

Units are millimetres. :class:`TorrentSpec` describes the standard Fractal
Design Torrent ATX mid-tower (544 x 242 x 530 mm) plus the published
compatibility numbers used by the clearance zones. The family envelope table
:data:`CASE_ENVELOPES` adds the Torrent Compact and Torrent Nano so downstream
designs (for example a PC rack) can size around any family member.

Case frame (all models): **+X** right across the case (left = 0, right = 242),
**+Y** toward the rear (front grille face at Y = 0), **+Z** up from the floor
(feet underside at Z = 0, top lid at Z = 530).
"""
from __future__ import annotations

from dataclasses import dataclass, replace

#: Side-panel materials offered by the Torrent family.
PANEL_MATERIALS: tuple[str, ...] = ("steel", "glass")


@dataclass(frozen=True)
class TorrentSpec:
    """Dimensions and published compatibility of the standard Fractal Torrent.

    The envelope follows Fractal Design's product page: 544 x 242 x 530 mm
    (L x W x H) overall and 525 x 242 x 495 mm without feet / protrusions /
    screws. The front grille therefore protrudes 19 mm (``depth_mm -
    body_depth_mm``) and the feet raise the 495 mm body by 35 mm
    (``height_mm - body_height_mm``). Interior positions are reconstructed
    from the numbered drawings in Fractal's Torrent user guide (see
    ``docs/PRODUCT_RESEARCH.md``) - they are a planning reference, not a
    vendor drawing.
    """

    key: str = "torrent"
    name: str = "Fractal Design Torrent"

    # --- published envelope (mm) -------------------------------------------
    width_mm: float = 242.0
    depth_mm: float = 544.0
    height_mm: float = 530.0
    body_depth_mm: float = 525.0  # without front protrusion
    body_height_mm: float = 495.0  # without feet

    # --- published compatibility (mm / counts) ------------------------------
    gpu_max_mm: float = 461.0  # from the expansion-slot bracket plane
    gpu_max_with_front_fans_mm: float = 423.0  # 461 mm minus 38 mm fan stack
    cpu_cooler_max_mm: float = 188.0
    psu_max_mm: float = 230.0
    drive_bays_35: int = 2
    drive_bays_25: int = 4
    expansion_slots: int = 7
    front_radiator_max_mm: int = 420
    bottom_radiator_max_mm: int = 420
    rear_radiator_max_mm: int = 140
    net_weight_kg: float = 10.4  # Black Solid; TG versions are 11.1 kg

    # --- side panels: steel (Solid) or tempered glass (TG) -------------------
    side_panel_mm: float = 1.2  # steel side panel thickness
    glass_panel_mm: float = 4.0  # tempered glass side panel thickness
    left_panel_material: str = "steel"  # "steel" or "glass"
    right_panel_material: str = "steel"  # "steel" or "glass"
    top_panel_mm: float = 5.0
    rear_panel_mm: float = 2.5
    bottom_panel_mm: float = 1.5
    tray_mm: float = 1.5
    tray_x_mm: float = 208.5  # motherboard tray plane (32 mm cable space behind)
    pcb_standoff_mm: float = 6.5
    pcb_thickness_mm: float = 1.6

    # --- front fans: 2 x 180 x 38 mm Dynamic X2 GP-18 (installed) -----------
    front_fan_count: int = 2
    front_fan_size_mm: float = 180.0
    front_fan_thickness_mm: float = 38.0
    front_fan_y_mm: float = 46.0  # inflow face behind the grille
    front_fan_z_centers_mm: tuple[float, float] = (202.0, 382.0)

    # --- bottom fans: 3 x 140 x 25 mm Dynamic X2 GP-14 (installed) ----------
    bottom_fan_count: int = 3
    bottom_fan_size_mm: float = 140.0
    bottom_fan_thickness_mm: float = 25.0
    bottom_fan_y_centers_mm: tuple[float, float, float] = (139.0, 284.0, 429.0)
    bottom_fan_z_mm: float = 40.0  # mounting face above the chassis bottom
    # 2 x 180 mm bottom option (bracket slots)
    bottom_fan_180_size_mm: float = 180.0
    bottom_fan_180_y_centers_mm: tuple[float, float] = (205.0, 395.0)

    # --- rear fan mount: 1 x 120/140 mm (no fan included) -------------------
    rear_fan_size_mm: float = 140.0
    rear_fan_center_mm: tuple[float, float] = (121.0, 336.0)  # (x, z) of the 140 frame

    # --- ATX motherboard reference (rests on the tray's standoffs) ----------
    mobo_y0_mm: float = 263.0  # PCB front edge
    mobo_y1_mm: float = 507.0  # PCB rear edge
    mobo_z0_mm: float = 128.0  # PCB bottom edge
    mobo_z1_mm: float = 433.0  # PCB top edge
    cpu_center_yz_mm: tuple[float, float] = (447.0, 338.0)
    expansion_slot_zs_mm: tuple[float, ...] = (
        300.0,
        279.68,
        259.36,
        239.04,
        218.72,
        198.40,
        178.08,
    )  # 20.32 mm pitch, 7 slots

    # --- PSU bay: ATX, top rear, up to 230 mm long --------------------------
    psu_size_mm: tuple[float, float, float] = (150.0, 86.0, 230.0)  # W x H x L
    psu_center_x_mm: float = 121.0
    psu_top_z_mm: float = 522.0

    def __post_init__(self) -> None:
        for material in (self.left_panel_material, self.right_panel_material):
            if material not in PANEL_MATERIALS:
                raise ValueError(
                    f"unknown side panel material {material!r}; choose from {PANEL_MATERIALS}"
                )
        if self.side_panel_mm <= 0.0 or self.glass_panel_mm <= 0.0:
            raise ValueError("side panel thicknesses must be positive")

    # --- derived geometry ---------------------------------------------------
    def panel_material(self, right: bool = False) -> str:
        """Side-panel material on the left (default) or right side."""
        return self.right_panel_material if right else self.left_panel_material

    def panel_thickness_mm(self, right: bool = False) -> float:
        """Thickness of the left (default) or right side panel."""
        return self.glass_panel_mm if self.panel_material(right) == "glass" else self.side_panel_mm

    @property
    def front_grille_mm(self) -> float:
        """Depth of the front fascia that protrudes ahead of the chassis."""
        return self.depth_mm - self.body_depth_mm

    @property
    def feet_height_mm(self) -> float:
        """Height the feet raise the 495 mm body off the floor."""
        return self.height_mm - self.body_height_mm

    @property
    def centre_x_mm(self) -> float:
        return self.width_mm / 2.0

    @property
    def front_fan_span_z_mm(self) -> tuple[float, float]:
        half = self.front_fan_size_mm / 2.0
        return (
            min(self.front_fan_z_centers_mm) - half,
            max(self.front_fan_z_centers_mm) + half,
        )

    @property
    def bottom_fan_span_x_mm(self) -> tuple[float, float]:
        half = self.bottom_fan_size_mm / 2.0
        return (self.centre_x_mm - half, self.centre_x_mm + half)

    @property
    def bottom_fan_span_y_mm(self) -> tuple[float, float]:
        half = self.bottom_fan_size_mm / 2.0
        return (
            min(self.bottom_fan_y_centers_mm) - half,
            max(self.bottom_fan_y_centers_mm) + half,
        )

    @property
    def pcb_x_mm(self) -> tuple[float, float]:
        """Motherboard PCB thickness range (it faces -X into the chamber)."""
        tray_front = self.tray_x_mm
        pcb_rear = tray_front - self.pcb_standoff_mm
        return (pcb_rear - self.pcb_thickness_mm, pcb_rear)

    @property
    def psu_box_mm(self) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
        """((x0, x1), (y0, y1), (z0, z1)) of the ATX PSU clearance/bay block."""
        width, height, length = self.psu_size_mm
        return (
            (self.psu_center_x_mm - width / 2.0, self.psu_center_x_mm + width / 2.0),
            (self.depth_mm - length, self.depth_mm),
            (self.psu_top_z_mm - height, self.psu_top_z_mm),
        )

    def gpu_zone_mm(
        self, front_fans: bool = True
    ) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
        """Nominal GPU clearance box ((x0, x1), (y0, y1), (z0, z1)).

        ``y1`` is the case rear plane (the expansion-slot bracket), so the box
        is exactly ``gpu_max_with_front_fans_mm`` (423 mm) long with the front
        fans fitted and ``gpu_max_mm`` (461 mm) long without them - the 38 mm
        fan stack is the difference.
        """
        y0 = self.depth_mm - (
            self.gpu_max_with_front_fans_mm if front_fans else self.gpu_max_mm
        )
        # GPU sits in the top expansion slots: ~130 mm tall (Z), ~140 mm wide (X)
        slot_z = self.expansion_slot_zs_mm[0]
        return (
            (self.pcb_x_mm[0] - 140.0, self.pcb_x_mm[0]),
            (y0, self.depth_mm),
            (slot_z - 65.0, slot_z + 65.0),
        )

    def cpu_cooler_zone_mm(
        self,
    ) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
        """Nominal CPU air-cooler clearance box from the PCB toward the glass."""
        cy, cz = self.cpu_center_yz_mm
        x1 = self.pcb_x_mm[0]
        return ((x1 - self.cpu_cooler_max_mm, x1), (cy - 70.0, cy + 70.0), (cz - 80.0, cz + 80.0))


#: The standard Torrent (Black Solid, steel side panels): the model that
#: :mod:`fractal_torrent.case` builds when no variant is named.
TORRENT = TorrentSpec()


def with_glass(left: bool = True, right: bool = True, *, base: TorrentSpec = TORRENT) -> TorrentSpec:
    """Return a copy of ``base`` with tempered glass side panel(s).

    ``with_glass()`` gives the Torrent TG (tempered glass on both sides,
    11.1 kg); ``with_glass(right=False)`` gives the TG case with a glass left
    panel and steel right panel (White RGB style, 10.8 kg).
    """
    lm = "glass" if left else "steel"
    rm = "glass" if right else "steel"
    key = "tg" if (left and right) else ("tg-left" if left else ("tg-right" if right else base.key))
    name = base.name
    weight = base.net_weight_kg
    if left and right:
        name, weight = "Fractal Design Torrent TG", 11.1
    elif left or right:
        name, weight = "Fractal Design Torrent TG (one glass panel)", 10.8
    return replace(
        base,
        key=key,
        name=name,
        left_panel_material=lm,
        right_panel_material=rm,
        net_weight_kg=weight,
    )


#: Torrent case variants (side panel material). ``solid`` is the default model
#: and the one exported to ``exports/torrent.step``; ``tg`` has tempered glass
#: panels on both sides and ``tg-left`` has glass left / steel right.
VARIANTS: dict[str, TorrentSpec] = {
    "solid": TORRENT,
    "tg": with_glass(left=True, right=True),
    "tg-left": with_glass(left=True, right=False),
}


@dataclass(frozen=True)
class CaseEnvelope:
    """Outer envelope of one Torrent-family case."""

    key: str
    name: str
    width_mm: float
    depth_mm: float
    height_mm: float
    net_weight_kg: float


#: Published outer envelopes (L x W x H, mm) of the Torrent family. Only the
#: standard ``torrent`` has a full 3D reference model here; the Compact and
#: Nano envelopes let downstream designs (for example a rack) be sized and
#: checked for them as well.
CASE_ENVELOPES: dict[str, CaseEnvelope] = {
    "torrent": CaseEnvelope("torrent", "Fractal Design Torrent", 242.0, 544.0, 530.0, 10.4),
    "torrent-compact": CaseEnvelope(
        "torrent-compact", "Fractal Design Torrent Compact", 222.0, 450.0, 467.0, 7.4
    ),
    "torrent-nano": CaseEnvelope(
        "torrent-nano", "Fractal Design Torrent Nano", 222.0, 417.0, 374.0, 5.5
    ),
}
