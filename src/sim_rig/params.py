# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Parameters for the Fortney Sim Rig.

Every dimension the geometry depends on lives here so a new rig configuration is
an entry in ``VARIANTS``, not a second copy of the model.  Units are millimetres;
angles are degrees.  The assembly frame matches the Fusion 360 design capture in
``reference/fusion-v1.0/Sim Rig.step``: +X across the rig (left to right), +Y from
the seat end to the pedal-deck end, +Z up, origin at the front-left-bottom corner
of the 40120 base frame.  The five existing 4080 base uprights from the Pro Rig
superstructure are kept in the reference placement (Y 800..880).
"""
from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Extrusion profiles (cross-section outside dimensions; lengths are per member)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ProfileSpec:
    """Outside envelope and cross-sectional area of one T-slot profile."""

    name: str
    width_mm: float
    height_mm: float
    section_area_mm2: float


PROFILES: dict[str, ProfileSpec] = {
    # 4-slot 40-series square section: true 40 x 40 mm member (1 module of the
    # 40120 family).  The Fusion capture's crossbar had been imported at 96.731 %
    # scale (38.693 mm); see README.md "4040 scale correction".
    "4040": ProfileSpec("4040", 40.0, 40.0, 666.033071),
    # 6-slot 40 x 80 member of the same 40-series family (2 modules).
    "4080": ProfileSpec("4080", 80.0, 40.0, 1262.264889),
    # 8-slot 40 x 120 base-frame rail (3 modules).
    "40120": ProfileSpec("40120", 120.0, 40.0, 1858.385596),
}


# ---------------------------------------------------------------------------
# Aluminium plates
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SlotParams:
    """Obround slot: centre, distance between arc centres, width and axis."""

    center_mm: tuple[float, float]
    span_mm: float
    width_mm: float = 10.0
    axis: str = "x"  # "x" = horizontal, "y" = vertical


@dataclass(frozen=True)
class SidePlateParams:
    """10 mm wheel-deck side plate, 2 off (left and right are not mirrored)."""

    length_mm: float = 360.0
    height_mm: float = 160.0
    thickness_mm: float = 10.0
    #: Height of the horizontal underside of the top band.
    shoulder_height_mm: float = 120.0
    #: Rounded lobe hanging below the shoulder (absolute plate coordinates).
    notch_center_mm: tuple[float, float] = (40.0, 80.0)
    notch_radius_mm: float = 12.5
    #: Angle from +U at which the notch's right tangent line rises to the shoulder.
    notch_exit_angle_deg: float = 65.0
    #: Large radius of the rear heel.
    heel_corner_radius_mm: float = 20.0
    #: Inclination of the rear diagonal from the shoulder down to the heel.
    heel_line_angle_deg: float = 60.0
    hole_diameter_mm: float = 10.0
    hole_positions_mm: tuple[tuple[float, float], ...] = (
        (20.0, 140.0),
        (60.0, 140.0),
        (340.0, 20.0),
        (340.0, 140.0),
    )
    slots: tuple[SlotParams, ...] = (
        # left vertical slot (30 mm overall)
        SlotParams((40.0, 90.0), 20.0, 10.0, "y"),
        # six top-row horizontal slots at V = 140
        SlotParams((110.0, 140.0), 20.0, 10.0, "x"),
        SlotParams((150.0, 140.0), 20.0, 10.0, "x"),
        SlotParams((190.0, 140.0), 20.0, 10.0, "x"),
        SlotParams((230.0, 140.0), 20.0, 10.0, "x"),
        SlotParams((270.0, 140.0), 20.0, 10.0, "x"),
        SlotParams((310.0, 140.0), 20.0, 10.0, "x"),
        # right vertical slot (50 mm overall)
        SlotParams((340.0, 80.0), 40.0, 10.0, "y"),
    )


@dataclass(frozen=True)
class TopPlateParams:
    """10 mm wheel-deck top plate, 1 off."""

    length_mm: float = 600.0
    depth_mm: float = 360.0
    thickness_mm: float = 10.0
    corner_hole_diameter_mm: float = 8.0
    corner_hole_positions_mm: tuple[tuple[float, float], ...] = (
        (30.0, 20.0),
        (30.0, 340.0),
        (570.0, 20.0),
        (570.0, 340.0),
    )
    slots: tuple[SlotParams, ...] = (
        # two vertical lights each side (130 mm overall)
        SlotParams((30.0, 100.0), 120.0, 10.0, "y"),
        SlotParams((30.0, 260.0), 120.0, 10.0, "y"),
        SlotParams((570.0, 100.0), 120.0, 10.0, "y"),
        SlotParams((570.0, 260.0), 120.0, 10.0, "y"),
        # four rows of two horizontal mounting slots (230 mm overall)
        SlotParams((180.0, 100.0), 220.0, 10.0, "x"),
        SlotParams((420.0, 100.0), 220.0, 10.0, "x"),
        SlotParams((180.0, 160.0), 220.0, 10.0, "x"),
        SlotParams((420.0, 160.0), 220.0, 10.0, "x"),
        SlotParams((180.0, 240.0), 220.0, 10.0, "x"),
        SlotParams((420.0, 240.0), 220.0, 10.0, "x"),
        SlotParams((180.0, 300.0), 220.0, 10.0, "x"),
        SlotParams((420.0, 300.0), 220.0, 10.0, "x"),
    )


SIDE_PLATE = SidePlateParams()
TOP_PLATE = TopPlateParams()


# ---------------------------------------------------------------------------
# Rig layout
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CrossmemberParams:
    """One 40120 crossmember spanning between the side rails."""

    center_x_mm: float
    center_y_mm: float
    length_mm: float


@dataclass(frozen=True)
class DeckCrossbarParams:
    """One 4040 crossbar underneath the wheel deck."""

    center_y_mm: float
    center_z_mm: float
    length_mm: float


@dataclass(frozen=True)
class UprightPairParams:
    """A pair of 4080 uprights standing outside the frame (X -40..0 and 580..620)."""

    profile: str = "4080"
    length_mm: float = 760.0
    x_min_mm: tuple[float, float] = (-40.0, 580.0)  # outer faces give 660 mm overall width
    y_min_mm: float = 800.0  # front face; the 80 mm deep post runs to y_min + 80


@dataclass(frozen=True)
class UpperLayerParams:
    """Second-level 40120 frame above the base rails (Fortney modification)."""

    profile: str = "40120"
    top_z_mm: float = 360.0
    side_length_mm: float = 1450.0
    side_x_mm: tuple[float, float] = (0.0, 540.0)
    side_y0_mm: float = 0.0
    front_crossmember_length_mm: float = 500.0
    front_crossmember_center_x_mm: float = 290.0
    front_crossmember_y0_mm: float = 1410.0  # flush with the base front crossmember


@dataclass(frozen=True)
class WheelMountParams:
    """Existing Pro Rig wheel mount plate + two approximate side brackets."""

    width_mm: float = 580.0
    height_mm: float = 160.0
    top_width_mm: float = 212.0
    shoulder_height_mm: float = 89.0
    thickness_mm: float = 4.0
    center_bore_mm: float = 110.0
    x_center_mm: float = 290.0
    plate_y_mm: float = 680.0  # local +Z faces -Y, so the plate occupies Y 676..680
    bottom_z_mm: float = 580.0
    bracket_size_mm: tuple[float, float, float] = (12.0, 116.0, 105.0)
    bracket_center_y_mm: float = 742.0
    bracket_center_z_mm: float = 622.0


WHEEL_MOUNT = WheelMountParams()


@dataclass(frozen=True)
class SecondPedalDeckParams:
    """Donor pedal deck re-used as an overhead inverted-pedal deck.

    The deck is the same five-part assembly as the baseline pedal deck (2 side
    plates, top plate, 2 x 4040 crossbars).  It is turned 180 degrees about Z
    (pointing the original heel end toward the driver) and tilted by
    ``tilt_deg`` with the seat-facing edge raised.  The lowest bolt slot feature
    of the tilted side plates (canonical U=40, V=80, lower arc centre of the
    30 mm vertical slot) is placed on the topmost side-face T-slot centreline of
    the upper 40120 beams (20 mm below the beam top), so the deck bolts to the
    beams instead of floating above them.
    """

    center_x_mm: float = 290.0
    center_y_mm: float = 1270.0
    tilt_deg: float = 15.0  # seat-facing (driver side) edge raised
    #: Side-plate feature (canonical U along deck length, V up the plate) placed
    #: on the upper 40120 beam's topmost side-face T-slot centreline.  (40, 80)
    #: is the lower arc centre of the left 30 mm vertical slot - the lowest
    #: bolt feature of the tilted deck - so a bolt at the bottom of that slot
    #: goes straight into the beam's top side slot at Z = upper top - 20 = 340.
    slot_align_u_mm: float = 40.0
    slot_align_v_mm: float = 80.0
    upper_slot_inset_mm: float = 20.0  # top side-face T-slot centre is 20 mm below beam top


@dataclass(frozen=True)
class MonitorStandParams:
    """Shared wheel/monitor uprights and triple-monitor head (Fortney mod).

    The two 4080 x 1210 uprights REPLACE the old separate wheel uprights and
    monitor uprights: one shared pair at X -40..0 / 580..620, Y 800..880,
    Z 0..1210 serves both the wheel mount plate (front, lower) and the
    triple-monitor head (above it).  The head is refreshed from tk-racing-pro
    v0.4.5 (plan-traced): 4080 x 1250 middle beam, tapered clamp plates on the
    beam's top-left and bottom-right with 8 corner brackets/bolts, centre VESA
    plate on the driver face, two 580 mm side arms pivoting at the clamp plate
    corners with pivot bolts, and outer 220 mm VESA plates parallel to the
    arms.  With ``head_mounted_in_front`` the beam sits on the driver-facing
    face of the shared uprights above the wheel mount (beam Y 760..800,
    Z 1020..1100), putting the monitors forward in line with the wheel plate
    instead of colliding with tall shared uprights behind them.
    """

    upright_profile: str = "4080"
    upright_length_mm: float = 1210.0
    upright_x_min_mm: tuple[float, float] = (-40.0, 580.0)
    upright_y_min_mm: float = 800.0  # shared wheel/monitor uprights Y 800..880
    behind_gap_mm: float = 0.0  # gap between upright face and crossbar face
    head_mounted_in_front: bool = True  # beam on front (driver-facing) face of shared uprights
    # Head geometry refreshed from tk-racing-pro v0.4.5 (plan-traced monitor stand)
    crossbar_profile: str = "4080"
    crossbar_length_mm: float = 1250.0
    crossbar_z_bottom_mm: float = 1020.0
    crossbar_height_mm: float = 80.0
    arm_profile: str = "4080"
    arm_length_mm: float = 580.0
    side_arm_angle_deg: float = 45.0
    pivot_from_arm_end_mm: float = 95.0
    plate_center_from_arm_end_mm: float = 285.0
    pivot_offset_x_mm: float = 730.0  # stock clamp-plate corner offset from centre X
    pivot_back_mm: float = 130.0  # pivot corner behind the beam's driver face
    clamp_plate_thickness_mm: float = 6.0
    plate_size_mm: float = 220.0
    plate_thickness_mm: float = 4.0
    vesa_inner_mm: float = 100.0
    vesa_outer_mm: float = 200.0
    center_x_mm: float = 290.0


MONITOR_STAND = MonitorStandParams()


@dataclass(frozen=True)
class PlexiPanelParams:
    """Clear 3 mm plexiglass side panels closing the cable channel.

    A panel spans the vertical gap between each base 40120 rail and the upper
    40120 beam directly above it, overlapping each beam by ``overlap_each_rail_mm``
    and bolting into the first open side-face T-slot (centred 20 mm in from each
    beam edge).  Two panels per side (outer + inner face of the 40 mm wide beam
    stack) enclose the 40 mm x 120 mm cavity as a hidden cable chase.
    """

    thickness_mm: float = 3.0
    length_mm: float = 160.0
    overlap_each_rail_mm: float = 40.0
    hole_diameter_mm: float = 6.5  # M6 clearance
    hole_end_inset_mm: float = 20.0  # hole centres from each panel end (along Y)
    hole_rail_inset_mm: float = 20.0  # first side-face slot centre from beam edge
    center_y_mm: float = 700.0  # legacy single-pair placement (unused by tiled runs)
    # vertical sheets between the wheel uprights and monitor uprights
    vertical_hole_pitch_mm: float = 160.0
    vertical_hole_end_margin_mm: float = 40.0


PLEXI_PANEL = PlexiPanelParams()


@dataclass(frozen=True)
class MonitorArrayParams:
    """LG 27GP83B-B monitors on the triple monitor stand plus an optional top screen.

    Between each VESA plate and the aluminium extrusion there is a 2 in
    (50.8 mm) mount stack which is not drawn - only the resulting space is
    modelled.  A 10 mm spacer separates each monitor's flat VESA back plane
    from the driver-facing face of its VESA plate so the cables can come out.
    The side monitors yaw out from the centre monitor and are positioned so
    their front inner corners just meet the centre monitor's front corners.
    A fourth monitor is flipped upside down in its own plane so its thick
    chin/bezel sits at the top, stacked with its bottom edge ``top_monitor_gap_mm``
    above the centre monitor's top edge (0 = flush), and pitched down so its
    screen normal passes through the point where the three lower monitors'
    normals converge (mounting not modeled yet).
    """

    monitor_width_mm: float = 614.2
    monitor_height_mm: float = 364.8
    monitor_depth_mm: float = 51.7
    mount_gap_mm: float = 50.8  # 2 in between VESA plate and extrusion (not drawn)
    spacer_mm: float = 10.0  # spacer between VESA plate face and monitor back
    side_yaw_deg: float = 45.0  # side monitor angle from the centre monitor
    side_contact_gap_mm: float = 0.0  # extra gap between touching front edges
    top_monitor_gap_mm: float = 0.0  # 4th monitor bottom edge at/flush with centre top edge
    top_monitor_upside_down: bool = True  # flip in-plane so thick chin/bezel is at the top


MONITORS = MonitorArrayParams()


#: Room floor in the rig frame = current RS ULTIMATE platform underside
#: (rs-ultimate @ 2b93f1d mounts the rig base underside at RS Z 300).
FLOOR_Z_MM: float = -300.0


@dataclass(frozen=True)
class SubwooferParams:
    """RSL Speedwoofer 10S MKII on the floor just right of the motion platform.

    The cabinet sits on the room floor (same level as the RS ULTIMATE platform
    underside, rig Z -300), just outboard of the platform's right edge (X 840)
    with a small gap, and its front-most extent flush with the platform's front
    edge (Y 1420).  The driver is aimed diagonally back toward the seat: 45 deg
    between -X (inward) and -Y (back toward the driver).  Port/amp face
    outboard/forward into open room.  ``platform_side="left"`` mirrors the
    layout to the platform's left edge if needed.
    """

    floor_z_mm: float = FLOOR_Z_MM  # same floor as the RS ULTIMATE platform underside
    yaw_deg: float = 45.0  # driver normal 45 deg from ±X inward toward seat (-Y)
    platform_side: str = "right"  # "right" or "left" of the motion platform
    platform_left_x_mm: float = -260.0
    platform_right_x_mm: float = 840.0
    platform_front_y_mm: float = 1420.0
    side_gap_mm: float = 15.0  # clear of the platform side edge
    include_grille: bool = False  # driver visible (grille off)


SUBWOOFER = SubwooferParams()


@dataclass(frozen=True)
class RigParams:
    """Dimensions and placement of the complete sim rig."""

    # --- base frame: two 1450 mm 40120 rails, three 500 mm 40120 crossmembers
    rail_profile: str = "40120"
    rail_length_mm: float = 1450.0
    rail_height_mm: float = 120.0
    frame_width_mm: float = 580.0  # outside X, left rail 0..40, right rail 540..580
    crossmember_profile: str = "40120"
    crossmembers: tuple[CrossmemberParams, ...] = (
        CrossmemberParams(center_x_mm=290.0, center_y_mm=20.0, length_mm=500.0),
        CrossmemberParams(center_x_mm=290.0, center_y_mm=470.0, length_mm=500.0),
        CrossmemberParams(center_x_mm=290.0, center_y_mm=1430.0, length_mm=500.0),
    )

    # --- wheel deck box: two side plates from the floor up to the top plate
    deck_y0_mm: float = 1090.0
    deck_depth_mm: float = 360.0
    deck_shoulder_height_mm: float = 160.0  # underside of the top plate
    deck_side_thickness_mm: float = 10.0  # side plates sit outside the 580 rails
    deck_crossbar_profile: str = "4040"
    deck_crossbars: tuple[DeckCrossbarParams, ...] = (
        DeckCrossbarParams(center_y_mm=1110.0, center_z_mm=140.0, length_mm=580.0),
        DeckCrossbarParams(center_y_mm=1430.0, center_z_mm=140.0, length_mm=580.0),
    )

    # --- superstructure carried from the Pro Rig (shifter side arm removed)
    # (the old 4080 x 760 wheel uprights are replaced by the shared 4080 x 1210
    #  wheel + monitor uprights in monitor_stand)
    wheel_mount: WheelMountParams = WheelMountParams()

    # --- Fortney modifications: second-level 40120 frame + donor front uprights
    upper_layer: UpperLayerParams = UpperLayerParams(top_z_mm=360.0)
    # front uprights sit in front of the chassis (Y 1450..1530), clear of the pedal deck
    front_uprights: UprightPairParams = UprightPairParams(y_min_mm=1450.0)
    second_deck: SecondPedalDeckParams = SecondPedalDeckParams()
    monitor_stand: MonitorStandParams = MonitorStandParams()
    monitors: MonitorArrayParams = MonitorArrayParams()
    subwoofer: SubwooferParams = SubwooferParams()
    plexi_panel: PlexiPanelParams = PlexiPanelParams()
    # rear corner 4080 uprights, top at the upper 40120 top (Z = 360) for now
    rear_uprights: UprightPairParams = UprightPairParams(length_mm=360.0, y_min_mm=0.0)


VARIANTS: dict[str, RigParams] = {
    "standard": RigParams(),
}
