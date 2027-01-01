# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Fortney Sim Rig assembly geometry.

The rig is twenty bodies: the ten-body TK Racing Pro baseline chassis plus the
superstructure carried over from the reference Pro Rig and Fortney's rebuild
additions.  The shifter side arm is deliberately not carried over.

Instance order of :func:`build_instances` (the reference STEP body index each
chassis body corresponds to is in brackets):

====  ===========================================================
 0    rail, 40120 x 1450, left            [ref 1]
 1    crossmember, 40120 x 500, front     [ref 2]
 2    rail, 40120 x 1450, right           [ref 3]
 3    crossmember, 40120 x 500, rear      [ref 4]
 4    crossmember, 40120 x 500, middle    [ref 5]
 5    side plate, left                    [ref 7]
 6    side plate, right                   [ref 8]
 7    top deck plate, 600 x 360 x 10      [ref 9]
 8    4040 crossbar x 580, deck front     [ref 10, 4040 scale corrected]
 9    4040 crossbar x 580, deck rear      [ref 11, 4040 scale corrected]
 10   existing Pro Rig upright, left       (4080 x 760, Y 800..880)
 11   existing Pro Rig upright, right      (4080 x 760, Y 800..880)
 12   existing Pro Rig wheel mount plate   (approx reference, Y 676..680)
 13   wheel mount bracket, left            (approx reference)
 14   wheel mount bracket, right           (approx reference)
 15   upper 40120 side beam, left          (Fortney mod, Z 240..360)
 16   upper 40120 side beam, right         (Fortney mod, Z 240..360)
 17   upper 40120 front crossmember        (Fortney mod, Y 1410..1450)
 18   donor 4080 front upright, left       (Fortney mod, Y 1450..1530)
 19   donor 4080 front upright, right      (Fortney mod, Y 1450..1530)
 20..24 second pedal deck (2 x 4040 crossbars, 2 side plates, top plate)
 25, 26 donor monitor stand uprights, left/right (4080 x 1210, Y 880..960)
 27    donor monitor stand crossbar, behind uprights (4080 x 805, Y 960..1000)
 28, 29 donor monitor side arms, left/right (4080 x 580, 20 deg outward)
 30..32 donor monitor VESA plates (centre + 2 side, 220 x 220 x 4)
 33, 34 donor monitor clamp plates (top-left + bottom-right, 160 x 130 x 6)
 35..42 donor monitor clamp corner brackets (8 x 26 mm cubes)
 43..70 3 mm plexiglass cable-run sheets: 24 tiled beam-gap panels + 4 vertical sheets
 71, 72 rear corner 4080 x 360 uprights, left/right (Fortney mod, Y 0..80, Z 0..360)
====  ===========================================================
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from build123d import Compound, Location, Part
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location

from .params import (
    PROFILES,
    VARIANTS,
    CrossmemberParams,
    MonitorArrayParams,
    MonitorStandParams,
    PlexiPanelParams,
    RigParams,
    SecondPedalDeckParams,
    UprightPairParams,
)
from .plates import build_plexi_panel, build_plexi_sheet, build_side_plate, build_top_plate
from .profiles import extrude_profile
from .superstructure import (
    build_monitor_bracket_h,
    build_monitor_bracket_v,
    build_monitor_clamp_bolt,
    build_monitor_clamp_plate,
    build_monitor_pivot_bolt,
    build_vesa_plate,
    build_wheel_mount_bracket,
    build_wheel_mount_plate,
)

DEFAULT_VARIANT = "standard"


@dataclass(frozen=True)
class RigInstance:
    """One placed solid in the rig assembly."""

    name: str
    part_key: str
    body: Part


def _placed(shape: Part, origin, ex, ey, ez) -> Part:
    """Return ``shape`` moved by the rigid frame (origin, ex, ey, ez)."""
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def _part_key(profile: str, length_mm: float) -> str:
    return f"extrusion-{profile}-{length_mm:g}"


def _plexi_height_mm(params: RigParams) -> float:
    """Panel height = beam gap + 2 x overlap (80 mm taller than the gap)."""
    upper = params.upper_layer
    upper_spec = PROFILES[upper.profile]
    upper_bottom = upper.top_z_mm - upper_spec.width_mm
    gap = upper_bottom - params.rail_height_mm
    return gap + 2.0 * params.plexi_panel.overlap_each_rail_mm


def _plexi_beam_key(params: RigParams, length_mm: float) -> str:
    panel = params.plexi_panel
    return (
        f"plexi-panel-{_plexi_height_mm(params):g}x{length_mm:g}"
        f"x{panel.thickness_mm:g}"
    )


def _tile_lengths(total_mm: float, nominal_mm: float) -> list[float]:
    """Split a run into nominal panels plus a clipped remainder panel."""
    if total_mm <= 1e-6:
        return []
    full = int(total_mm // nominal_mm)
    rem = total_mm - full * nominal_mm
    out = [nominal_mm] * full
    if rem > 1e-6:
        out.append(rem)
    return out


def _plexi_beam_runs(params: RigParams) -> dict[tuple[str, str], tuple[float, float]]:
    """Y start/end of the beam-gap plexi runs for each side and face.

    Outer face runs from the rear upright face to the wheel upright; inner face
    runs from the rear upright face to the floor pedal deck's front edge.
    """
    rear_depth = PROFILES[params.rear_uprights.profile].width_mm
    start = params.rear_uprights.y_min_mm + rear_depth
    wheel_front = params.monitor_stand.upright_y_min_mm
    pedal_front = params.deck_y0_mm
    return {
        ("left", "outer"): (start, wheel_front),
        ("left", "inner"): (start, pedal_front),
        ("right", "outer"): (start, wheel_front),
        ("right", "inner"): (start, pedal_front),
    }


def _extrusion_lengths(params: RigParams) -> dict[str, set[float]]:
    """Collect every extrusion profile/length the rig uses for :func:`build_parts`."""
    lengths: dict[str, set[float]] = {}

    def add(profile: str, length: float) -> None:
        lengths.setdefault(profile, set()).add(length)

    add(params.rail_profile, params.rail_length_mm)
    for crossmember in params.crossmembers:
        add(params.crossmember_profile, crossmember.length_mm)
    for bar in params.deck_crossbars:
        add(params.deck_crossbar_profile, bar.length_mm)
    add(params.upper_layer.profile, params.upper_layer.side_length_mm)
    add(params.upper_layer.profile, params.upper_layer.front_crossmember_length_mm)
    for pair in (params.front_uprights, params.rear_uprights):
        add(pair.profile, pair.length_mm)
    monitor = params.monitor_stand
    add(monitor.upright_profile, monitor.upright_length_mm)
    add(monitor.crossbar_profile, monitor.crossbar_length_mm)
    add(monitor.arm_profile, monitor.arm_length_mm)
    return lengths


def build_parts(params: RigParams | None = None) -> dict[str, Part]:
    """Build the unique parts of the rig in their local frames (no placement)."""
    params = params or VARIANTS[DEFAULT_VARIANT]
    parts: dict[str, Part] = {
        "plate-side": build_side_plate(),
        "plate-top": build_top_plate(),
        "plate-wheel-mount": build_wheel_mount_plate(params.wheel_mount),
        "bracket-wheel-mount": build_wheel_mount_bracket(params.wheel_mount),
        "plate-vesa-220": build_vesa_plate(params.monitor_stand),
        "plate-monitor-clamp-left": build_monitor_clamp_plate(params.monitor_stand, -1.0),
        "plate-monitor-clamp-right": build_monitor_clamp_plate(params.monitor_stand, 1.0),
        "bracket-monitor-clamp-h": build_monitor_bracket_h(params.monitor_stand),
        "bracket-monitor-clamp-v": build_monitor_bracket_v(params.monitor_stand),
        "bolt-monitor-clamp": build_monitor_clamp_bolt(params.monitor_stand),
        "bolt-monitor-pivot": build_monitor_pivot_bolt(params.monitor_stand),
    }
    panel = params.plexi_panel
    height = _plexi_height_mm(params)
    beam_lengths: set[float] = set()
    for start, end in _plexi_beam_runs(params).values():
        beam_lengths.update(_tile_lengths(end - start, panel.length_mm))
    for length in sorted(beam_lengths):
        parts[_plexi_beam_key(params, length)] = build_plexi_panel(
            height, panel, length_mm=length
        )
    for profile, lengths in _extrusion_lengths(params).items():
        for length in sorted(lengths):
            parts[_part_key(profile, length)] = extrude_profile(profile, length)
    return parts


def _upright_instances(pair: UprightPairParams, label: str) -> list[RigInstance]:
    """Place a left/right pair of 4080 uprights outside the base frame."""
    profile = PROFILES[pair.profile]
    # local section x (80) -> -Y, local section y (40) -> +X, length -> +Z
    frame = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
    instances: list[RigInstance] = []
    for side, x_min in zip(("left", "right"), pair.x_min_mm):
        instances.append(
            RigInstance(
                f"{label}-{side}",
                _part_key(pair.profile, pair.length_mm),
                _placed(
                    extrude_profile(pair.profile, pair.length_mm),
                    (x_min, pair.y_min_mm + profile.width_mm, 0.0),
                    *frame,
                ),
            )
        )
    return instances


def _second_deck_instances(params: RigParams) -> list[RigInstance]:
    """Place the donor pedal deck above the upper 40120 beams as an inverted deck.

    The deck is modelled in its canonical pedal-deck pose (X -10..590,
    Y 0..360, Z 0..170), turned 180 degrees about Z about its top-plate
    centre (so the original heel end points at the driver), then tilted about
    the X axis with the seat-facing edge raised.  It is positioned so the
    lowest bolt slot feature of the tilted side plates (canonical U=40, V=80,
    lower arc centre of the 30 mm vertical slot) lands exactly on the topmost
    side-face T-slot centreline of the upper 40120 beams (20 mm below the beam
    top), letting the deck bolt into the beams instead of floating in space.
    """
    deck: SecondPedalDeckParams = params.second_deck
    side_frame = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    bar_frame = ((0, 1, 0), (0, 0, 1), (1, 0, 0))

    canonical: list[tuple[str, str, Part]] = []
    # Canonical X is flipped 180 deg in world, so canonical +X becomes world left.
    for side, x0 in (("right", -params.deck_side_thickness_mm), ("left", params.frame_width_mm)):
        canonical.append(
            (
                f"inverted-deck-side-{side}",
                "plate-side",
                _placed(build_side_plate(), (x0, 0.0, 0.0), *side_frame),
            )
        )
    canonical.append(
        (
            "inverted-deck-top-plate",
            "plate-top",
            _placed(
                build_top_plate(),
                (-params.deck_side_thickness_mm, 0.0, params.deck_shoulder_height_mm),
                (1, 0, 0), (0, 1, 0), (0, 0, 1),
            ),
        )
    )
    bar_spec = PROFILES[params.deck_crossbar_profile]
    bar_w, bar_h = bar_spec.width_mm, bar_spec.height_mm
    for i, bar in enumerate(params.deck_crossbars, start=1):
        # canonical deck Y = 0..360: crossbar centres are 20 and 340
        center_y_local = bar.center_y_mm - params.deck_y0_mm
        center_z_local = bar.center_z_mm
        canonical.append(
            (
                f"inverted-deck-crossbar-{i}",
                _part_key(params.deck_crossbar_profile, bar.length_mm),
                _placed(
                    extrude_profile(params.deck_crossbar_profile, bar.length_mm),
                    (0.0, center_y_local - bar_w / 2.0, center_z_local - bar_h / 2.0),
                    *bar_frame,
                ),
            )
        )

    # Rigid rotation: R = Rx(-tilt) @ Rz(180).  Applied to canonical points;
    # positive tilt raises the seat-facing (world -Y) edge after the 180 flip.
    theta = math.radians(deck.tilt_deg)
    c, s = math.cos(theta), math.sin(theta)
    ex, ey, ez = (-1.0, 0.0, 0.0), (0.0, -c, s), (0.0, s, c)

    # Top-plate top-surface centre in canonical coordinates (deck spans Y 0..360).
    t0x, t0y, t0z = 290.0, 180.0, 170.0
    rot_t0 = (
        ex[0] * t0x + ey[0] * t0y + ez[0] * t0z,
        ex[1] * t0x + ey[1] * t0y + ez[1] * t0z,
        ex[2] * t0x + ey[2] * t0y + ez[2] * t0z,
    )
    origin0 = (
        deck.center_x_mm - rot_t0[0],
        deck.center_y_mm - rot_t0[1],
        -rot_t0[2],
    )

    # Align the lowest side-plate bolt slot (canonical U=40, V=80; lower arc
    # centre of the 30 mm vertical slot) with the upper beams' topmost
    # side-face T-slot centreline: Z = upper top - 20 mm = 340 mm.
    target_z = params.upper_layer.top_z_mm - deck.upper_slot_inset_mm
    canonical_slot_z = s * deck.slot_align_u_mm + c * deck.slot_align_v_mm
    origin = (
        origin0[0],
        origin0[1],
        target_z - canonical_slot_z,
    )

    return [
        RigInstance(name, part_key, _placed(body, origin, ex, ey, ez))
        for name, part_key, body in canonical
    ]


def _monitor_beam_front_y(params: RigParams) -> float:
    """Y of the monitor middle beam's driver-facing face.

    Shared tall uprights occupy Y 800..880.  With ``head_mounted_in_front`` the
    beam sits on their driver-facing face above the wheel mount (beam Y
    760..800, driver face 760); otherwise it sits on their rear face.
    """
    mon = params.monitor_stand
    beam_depth = PROFILES[mon.crossbar_profile].height_mm
    upright_depth = PROFILES[mon.upright_profile].width_mm
    if mon.head_mounted_in_front:
        return mon.upright_y_min_mm - beam_depth - mon.behind_gap_mm
    return mon.upright_y_min_mm + upright_depth + mon.behind_gap_mm


@dataclass(frozen=True)
class MonitorPlacement:
    """Placement of one LG 27GP83B-B monitor and its VESA plate in the rig frame."""

    name: str
    normal: tuple[float, float]  # unit XY normal pointing toward the driver
    plate_center: tuple[float, float, float]
    plate_frame: tuple[tuple[float, float, float], ...]
    monitor_origin: tuple[float, float, float]
    monitor_frame: tuple[tuple[float, float, float], ...]


@dataclass(frozen=True)
class MonitorArrayLayout:
    """Solved layout for the three-monitor array on the v0.4.5 stand head."""

    beam_front_y_mm: float
    z_mid_mm: float
    side_yaw_deg: float
    mount_gap_mm: float
    spacer_mm: float
    side_arm_t_mm: float  # pivot to side VESA plate centre along the arm
    side_pivots: dict[str, tuple[float, float]]
    center_plate_center: tuple[float, float, float]
    placements: dict[str, MonitorPlacement]


def monitor_array_layout(params: RigParams) -> MonitorArrayLayout:
    """Solve VESA plate / arm / monitor positions for the three-monitor array.

    Centre monitor sits on the beam's driver face, shifted forward by the 2 in
    (50.8 mm) undrawn mount gap.  Each side monitor is yawed by
    ``monitors.side_yaw_deg`` and positioned so its front inner corner just
    meets the centre monitor's front corner (a tiny optional gap allowed).
    The side VESA plates sit 2 in + plate half-thickness in front of their arm
    centreline; the side arms pivot at the shifted clamp-plate corners and slide
    along the arm (``side_arm_t_mm``) so the plates land on the monitors' VESA
    centres.  Monitors sit ``spacer_mm`` in front of each plate.
    """
    mon: MonitorStandParams = params.monitor_stand
    arr: MonitorArrayParams = params.monitors
    beam_front_y = _monitor_beam_front_y(params)
    z_bottom = mon.crossbar_z_bottom_mm
    z_mid = z_bottom + mon.crossbar_height_mm / 2.0
    plate_half = mon.plate_thickness_mm / 2.0
    plate_standoff = 22.0  # stock plate centre offset from arm centreline
    w = arr.monitor_width_mm
    d = arr.monitor_depth_mm
    theta = math.radians(arr.side_yaw_deg)
    s, c = math.sin(theta), math.cos(theta)
    back_off = plate_half + arr.spacer_mm
    m_norm = plate_standoff + arr.mount_gap_mm
    cx = mon.center_x_mm

    # Centre VESA plate / monitor (normal points straight at the driver, -Y)
    n_c = (0.0, -1.0)
    center_plate = (cx, beam_front_y - plate_half - arr.mount_gap_mm, z_mid)
    center_back = (center_plate[0] + n_c[0] * back_off, center_plate[1] + n_c[1] * back_off, z_mid)
    center_origin = (
        center_back[0] + n_c[0] * d,
        center_back[1] + n_c[1] * d,
        z_mid,
    )
    # Monitor local frame from its driver-facing normal n: local X = (ny, -nx, 0)
    # (horizontal across the panel), local Y = +Z (up), local Z = (-nx, -ny, 0)
    # (from screen front toward the back / mount plate).
    def _monitor_frame(nx: float, ny: float):
        return ((ny, -nx, 0.0), (0.0, 0.0, 1.0), (-nx, -ny, 0.0))

    center_place = MonitorPlacement(
        name="centre",
        normal=n_c,
        plate_center=center_plate,
        plate_frame=((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)),
        monitor_origin=center_origin,
        monitor_frame=_monitor_frame(*n_c),
    )

    # Side monitors: left (side=-1) then mirror for right (+1)
    pivot_y = beam_front_y - mon.pivot_back_mm
    target_x = cx - w / 2.0 - arr.side_contact_gap_mm
    target_y = center_back[1] + n_c[1] * d  # centre monitor front plane Y
    m_total = m_norm + back_off
    t_arm = (pivot_y - target_y - s * m_total + (w / 2.0) * c - d * s) / c
    pivot_x_left = target_x + s * t_arm - c * m_total - (w / 2.0) * s - d * c
    pivot_x_right = 2.0 * cx - pivot_x_left

    n_left = (c, -s)
    d_left = (-s, -c)
    p_left = (
        pivot_x_left + d_left[0] * t_arm + n_left[0] * m_norm,
        pivot_y + d_left[1] * t_arm + n_left[1] * m_norm,
        z_mid,
    )
    p_right = (2.0 * cx - p_left[0], p_left[1], p_left[2])
    n_right = (-c, -s)

    def _side_placement(name, nxy, p):
        nx, ny = nxy
        back = (p[0] + nx * back_off, p[1] + ny * back_off, z_mid)
        origin = (back[0] + nx * d, back[1] + ny * d, z_mid)
        return MonitorPlacement(
            name=name,
            normal=nxy,
            plate_center=p,
            plate_frame=((0.0, 0.0, 1.0), (ny, -nx, 0.0), (nx, ny, 0.0)),
            monitor_origin=origin,
            monitor_frame=_monitor_frame(nx, ny),
        )

    placements = {
        "centre": center_place,
        "left": _side_placement("left", n_left, p_left),
        "right": _side_placement("right", n_right, p_right),
    }
    return MonitorArrayLayout(
        beam_front_y_mm=beam_front_y,
        z_mid_mm=z_mid,
        side_yaw_deg=arr.side_yaw_deg,
        mount_gap_mm=arr.mount_gap_mm,
        spacer_mm=arr.spacer_mm,
        side_arm_t_mm=t_arm,
        side_pivots={"left": (pivot_x_left, pivot_y), "right": (pivot_x_right, pivot_y)},
        center_plate_center=center_plate,
        placements=placements,
    )


@dataclass(frozen=True)
class TopMonitorPlacement:
    """Fourth monitor stacked above the centre monitor, aimed at the convergence point."""

    origin: tuple[float, float, float]  # front-plane centre (local z = 0)
    frame: tuple[tuple[float, float, float], ...]
    normal: tuple[float, float, float]  # screen normal (toward driver, pitched down)
    pitch_down_deg: float
    upside_down: bool  # flipped in-plane so the thick chin/bezel is at the top
    convergence_point: tuple[float, float, float]


def monitor_convergence_point(params: RigParams) -> tuple[float, float, float]:
    """Point where the centre and side monitor screen-centre normals meet."""
    layout = monitor_array_layout(params)
    centre = layout.placements["centre"]
    left = layout.placements["left"]
    nx, ny = left.normal
    t = (centre.monitor_origin[0] - left.monitor_origin[0]) / nx
    return (
        centre.monitor_origin[0],
        left.monitor_origin[1] + ny * t,
        layout.z_mid_mm,
    )


def top_monitor_placement(params: RigParams) -> TopMonitorPlacement:
    """Place the 4th LG 27GP83B-B above the centre monitor, aimed at the seat.

    The top monitor is centred on the centre monitor's X axis and its physical
    bottom (screen-side) edge is anchored to the centre monitor's **top front
    edge**: same screen-plane Y, with Z at the centre top edge plus
    ``top_monitor_gap_mm`` (0 = flush and aligned).  It is pitched back about
    X, and its screen-plane centre moves back with the tilt so the lowest edge
    stays on that centre top edge instead of swinging forward.  With
    ``top_monitor_upside_down`` it is flipped 180 deg in its own plane so the
    thick chin/bezel (originally at the bottom) sits at the top.  The pitch is
    solved so its screen-centre normal passes through the convergence point of
    the three lower monitors (the driver's head, ideally).  Only the screen
    placement is solved; no bracket or mount is modelled yet.
    """
    arr = params.monitors
    layout = monitor_array_layout(params)
    centre_origin = layout.placements["centre"].monitor_origin
    conv = monitor_convergence_point(params)
    half_h = arr.monitor_height_mm / 2.0
    # Physical bottom edge target: centre monitor's top front edge, at the
    # centre screen-plane Y and top-edge Z (+ optional gap).
    bottom_y = centre_origin[1]
    bottom_z = layout.z_mid_mm + half_h + arr.top_monitor_gap_mm
    theta = math.radians(25.0)
    for _ in range(50):
        s, c = math.sin(theta), math.cos(theta)
        # Bottom edge = origin + half_h * (0, s, -c) for either in-plane roll,
        # so origin = bottom target - half_h * (0, s, -c).
        py = bottom_y - s * half_h
        pz = bottom_z + c * half_h
        theta = math.atan2(pz - conv[2], py - conv[1])
    s, c = math.sin(theta), math.cos(theta)
    origin = (
        centre_origin[0],
        bottom_y - s * half_h,
        bottom_z + c * half_h,
    )
    # Screen normal d = (0, -c, -s); local Z (back) = -d = (0, c, s).
    # Unflipped local frame is X=(-1,0,0), Y=(0,-s,c).  Flipping the panel
    # upside down in its own plane reverses local X and Y (moving the thick
    # chin from local -Y to local +Y, hence to the top) while local Z and the
    # screen normal stay unchanged.
    normal = (0.0, -c, -s)
    if arr.top_monitor_upside_down:
        frame = ((1.0, 0.0, 0.0), (0.0, s, -c), (0.0, c, s))
    else:
        frame = ((-1.0, 0.0, 0.0), (0.0, -s, c), (0.0, c, s))
    return TopMonitorPlacement(
        origin=origin,
        frame=frame,
        normal=normal,
        pitch_down_deg=math.degrees(theta),
        upside_down=arr.top_monitor_upside_down,
        convergence_point=conv,
    )


def _monitor_stand_instances(params: RigParams) -> list[RigInstance]:
    """Mount donor monitor uprights, the v0.4.5 head and the monitor array layout."""
    mon: MonitorStandParams = params.monitor_stand
    layout = monitor_array_layout(params)
    instances: list[RigInstance] = []

    # 1) two donor monitor uprights: same orientation as the wheel uprights
    instances.extend(
        _upright_instances(
            UprightPairParams(
                profile=mon.upright_profile,
                length_mm=mon.upright_length_mm,
                x_min_mm=mon.upright_x_min_mm,
                y_min_mm=mon.upright_y_min_mm,
            ),
            "upright-shared",
        )
    )

    # 2) middle beam on the shared uprights; driver-facing face at beam_front_y
    beam_front_y = layout.beam_front_y_mm
    z_bottom = mon.crossbar_z_bottom_mm
    z_top = z_bottom + mon.crossbar_height_mm
    identity = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    # local x(80) -> +Z, local y(40) -> +Y, local z(length) -> -X
    cross_frame = ((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0))
    instances.append(
        RigInstance(
            "monitor-crossbar",
            _part_key(mon.crossbar_profile, mon.crossbar_length_mm),
            _placed(
                extrude_profile(mon.crossbar_profile, mon.crossbar_length_mm),
                (mon.center_x_mm + mon.crossbar_length_mm / 2.0, beam_front_y, z_bottom),
                *cross_frame,
            ),
        )
    )

    # 3) centre VESA plate: 2 in undrawn mount gap in front of the beam face
    centre_place = layout.placements["centre"]
    instances.append(
        RigInstance(
            "monitor-vesa-centre",
            "plate-vesa-220",
            _placed(build_vesa_plate(mon), centre_place.plate_center, *centre_place.plate_frame),
        )
    )

    bracket_index = 0
    for side, plate_z, side_name in (
        (-1.0, z_top + 6.0, "left"),
        (1.0, z_bottom - 6.0, "right"),
    ):
        top_plate = side < 0
        pivot_x, pivot_y = layout.side_pivots[side_name]
        place = layout.placements[side_name]
        # 4) tapered clamp plate shifted inward with the solved arm pivot
        #    (local clamp pivot corner is at side * 730 from plate origin X).
        instances.append(
            RigInstance(
                f"monitor-clamp-plate-{side_name}",
                f"plate-monitor-clamp-{side_name}",
                _placed(
                    build_monitor_clamp_plate(mon, side),
                    (pivot_x - side * 730.0, beam_front_y, plate_z - mon.clamp_plate_thickness_mm),
                    *identity,
                ),
            )
        )
        # 5) four corner brackets clamping each plate to the beam rear face
        for bx in (pivot_x - side * 54.0, pivot_x - side * 154.0):
            if top_plate:
                wedge_z, outer_z = z_top, z_top + mon.clamp_plate_thickness_mm
                zs = -1.0
            else:
                wedge_z, outer_z = z_bottom, z_bottom - mon.clamp_plate_thickness_mm
                zs = 1.0
            for base_z, sign in ((wedge_z, zs), (outer_z, -zs)):
                bracket_index += 1
                instances.append(
                    RigInstance(
                        f"monitor-clamp-bracket-h-{bracket_index:02d}",
                        "bracket-monitor-clamp-h",
                        _placed(
                            build_monitor_bracket_h(mon),
                            (bx, beam_front_y - 12.0, base_z + sign * 2.0),
                            *identity,
                        ),
                    )
                )
                instances.append(
                    RigInstance(
                        f"monitor-clamp-bracket-v-{bracket_index:02d}",
                        "bracket-monitor-clamp-v",
                        _placed(
                            build_monitor_bracket_v(mon),
                            (bx, beam_front_y - 2.0, base_z + sign * 12.0),
                            *identity,
                        ),
                    )
                )
                instances.append(
                    RigInstance(
                        f"monitor-clamp-bolt-{bracket_index:02d}",
                        "bolt-monitor-clamp",
                        _placed(
                            build_monitor_clamp_bolt(mon),
                            (bx, beam_front_y - 12.0, outer_z - zs * 4.0),
                            *identity,
                        ),
                    )
                )

        # 6) side arm pivoting at the shifted clamp plate corner, swung at side_yaw_deg
        ang = math.radians(layout.side_yaw_deg)
        s, c = math.sin(ang), math.cos(ang)
        dx, dy = side * s, -c
        in_x = pivot_x - dx * mon.pivot_from_arm_end_mm
        in_y = pivot_y - dy * mon.pivot_from_arm_end_mm
        ey = (dy, -dx, 0.0)
        instances.append(
            RigInstance(
                f"monitor-arm-{side_name}",
                _part_key(mon.arm_profile, mon.arm_length_mm),
                _placed(
                    extrude_profile(mon.arm_profile, mon.arm_length_mm),
                    (in_x - ey[0] * 20.0, in_y - ey[1] * 20.0, z_bottom),
                    (0.0, 0.0, 1.0), ey, (dx, dy, 0.0),
                ),
            )
        )
        instances.append(
            RigInstance(
                f"monitor-pivot-bolt-{side_name}",
                "bolt-monitor-pivot",
                _placed(
                    build_monitor_pivot_bolt(mon),
                    (pivot_x, pivot_y, z_bottom - 2.0),
                    *identity,
                ),
            )
        )
        # 7) outer VESA plate at the solved side placement (2 in ahead of arm)
        instances.append(
            RigInstance(
                f"monitor-vesa-{side_name}",
                "plate-vesa-220",
                _placed(build_vesa_plate(mon), place.plate_center, *place.plate_frame),
            )
        )

    return instances


def _plexi_panel_instances(params: RigParams) -> list[RigInstance]:
    """Tile the 3 mm plexiglass cable-channel panels around the rig.

    * Beam-gap runs: outer face from the rear upright to the wheel upright
      (Y 80..800 -> 4 x 160 + 80); inner face from the rear upright to the
      front edge of the floor pedal deck (Y 80..1090 -> 6 x 160 + 50), both
      left and right.  Each 200 mm tall panel overlaps both 40120 beams by 40 mm.
    * Vertical between-upright sheets: between the wheel uprights (end Y 880)
      and monitor uprights (start Y 960), overlapping each upright by 40 mm
      (Y 840..1000).  Outer sheets run floor to wheel-upright top (Z 0..760);
      inner sheets run from the top of the upper 40120 (Z 360) to Z 760.
    """
    panel: PlexiPanelParams = params.plexi_panel
    height = _plexi_height_mm(params)
    overlap = panel.overlap_each_rail_mm
    z_bottom = params.rail_height_mm - overlap
    t = panel.thickness_mm
    beam_w = PROFILES[params.rail_profile].height_mm  # 40 mm beam width (local y)
    frame_width = params.frame_width_mm
    # local x(length/width) -> +Y, local y(height) -> +Z, local z(thickness) -> +X
    frame = ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    x_by_face = {
        ("left", "outer"): -t,
        ("left", "inner"): beam_w,
        ("right", "inner"): frame_width - beam_w - t,
        ("right", "outer"): frame_width,
    }
    instances: list[RigInstance] = []
    for (side, face), (start, end) in _plexi_beam_runs(params).items():
        x0 = x_by_face[(side, face)]
        y = start
        for index, length in enumerate(_tile_lengths(end - start, panel.length_mm), start=1):
            instances.append(
                RigInstance(
                    f"plexi-{side}-{face}-{index:02d}",
                    _plexi_beam_key(params, length),
                    _placed(
                        build_plexi_panel(height, panel, length_mm=length),
                        (x0, y, z_bottom),
                        *frame,
                    ),
                )
            )
            y += length
    return instances


def build_instances(params: RigParams | None = None) -> list[RigInstance]:
    """Build every body of the rig fully placed, in the order documented above."""
    params = params or VARIANTS[DEFAULT_VARIANT]
    rail_spec = PROFILES[params.rail_profile]
    bar_spec = PROFILES[params.deck_crossbar_profile]
    rail_h = rail_spec.height_mm  # 40
    rail_w = rail_spec.width_mm  # 120
    bar_w = bar_spec.width_mm
    bar_h = bar_spec.height_mm

    instances: list[RigInstance] = []

    # ------------------------------------------------------------------
    # Baseline chassis (10 bodies, identical to tk-racing-pro v0.4.0)
    # ------------------------------------------------------------------

    # 0 - left rail: section x(120) -> +Z, y(40) -> +X, z(len) -> +Y
    rail_frame = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    instances.append(
        RigInstance(
            "rail-left-40120",
            _part_key(params.rail_profile, params.rail_length_mm),
            _placed(
                extrude_profile(params.rail_profile, params.rail_length_mm),
                (0.0, 0.0, 0.0),
                *rail_frame,
            ),
        )
    )

    # crossmembers: section width x(120) -> -Z, height y(40) -> +Y, length z -> +X
    cross_frame = ((0, 0, -1), (0, 1, 0), (1, 0, 0))

    def crossmember(c: CrossmemberParams) -> RigInstance:
        origin = (c.center_x_mm - c.length_mm / 2.0, c.center_y_mm - rail_h / 2.0, rail_w)
        return RigInstance(
            f"crossmember-40120-{c.center_y_mm:g}",
            _part_key(params.crossmember_profile, c.length_mm),
            _placed(extrude_profile(params.crossmember_profile, c.length_mm), origin, *cross_frame),
        )

    front, middle, rear = params.crossmembers
    # 1 - front crossmember
    instances.append(crossmember(front))
    # 2 - right rail
    instances.append(
        RigInstance(
            "rail-right-40120",
            _part_key(params.rail_profile, params.rail_length_mm),
            _placed(
                extrude_profile(params.rail_profile, params.rail_length_mm),
                (params.frame_width_mm - rail_h, 0.0, 0.0),
                *rail_frame,
            ),
        )
    )
    # 3 - rear crossmember, 4 - middle crossmember
    instances.append(crossmember(rear))
    instances.append(crossmember(middle))

    # 5, 6 - side plates: local (length, height, thickness) -> (Y, Z, X)
    side_frame = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    for name, x0 in (
        ("side-plate-left", -params.deck_side_thickness_mm),
        ("side-plate-right", params.frame_width_mm),
    ):
        instances.append(
            RigInstance(
                name,
                "plate-side",
                _placed(
                    build_side_plate(),
                    (x0, params.deck_y0_mm, 0.0),
                    *side_frame,
                ),
            )
        )

    # 7 - top deck plate: local XY -> world XY, thickness -> +Z
    instances.append(
        RigInstance(
            "deck-top-plate",
            "plate-top",
            _placed(
                build_top_plate(),
                (-params.deck_side_thickness_mm, params.deck_y0_mm, params.deck_shoulder_height_mm),
                (1, 0, 0), (0, 1, 0), (0, 0, 1),
            ),
        )
    )

    # 8, 9 - 4040 crossbars under the deck: x(width) -> +Y, y(height) -> +Z, z(length) -> +X
    bar_frame = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
    for i, bar in enumerate(params.deck_crossbars, start=1):
        origin = (0.0, bar.center_y_mm - bar_w / 2.0, bar.center_z_mm - bar_h / 2.0)
        instances.append(
            RigInstance(
                f"deck-crossbar-4040-{i}",
                _part_key(params.deck_crossbar_profile, bar.length_mm),
                _placed(
                    extrude_profile(params.deck_crossbar_profile, bar.length_mm),
                    origin,
                    *bar_frame,
                ),
            )
        )

    # ------------------------------------------------------------------
    # Existing Pro Rig superstructure carried over (shifter arm removed)
    # ------------------------------------------------------------------

    # 12 - wheel mount plate (local XY -> world XZ, +Z local -> -Y world)
    wm = params.wheel_mount
    instances.append(
        RigInstance(
            "wheel-mount-plate",
            "plate-wheel-mount",
            _placed(
                build_wheel_mount_plate(wm),
                (wm.x_center_mm, wm.plate_y_mm, wm.bottom_z_mm),
                (1, 0, 0), (0, 0, 1), (0, -1, 0),
            ),
        )
    )
    # 13, 14 - approximate wheel mount side brackets
    for side, x_center in (
        ("left", wm.x_center_mm - wm.width_mm / 2.0),
        ("right", wm.x_center_mm + wm.width_mm / 2.0),
    ):
        instances.append(
            RigInstance(
                f"wheel-mount-bracket-{side}",
                "bracket-wheel-mount",
                _placed(
                    build_wheel_mount_bracket(wm),
                    (x_center, wm.bracket_center_y_mm, wm.bracket_center_z_mm),
                    (1, 0, 0), (0, 1, 0), (0, 0, 1),
                ),
            )
        )

    # ------------------------------------------------------------------
    # Fortney modifications: second-level 40120 frame + donor front uprights
    # ------------------------------------------------------------------
    upper = params.upper_layer
    upper_spec = PROFILES[upper.profile]
    # 40120 section local x(120) -> +Z, so top_z - 120 is the beam underside
    upper_z_bottom = upper.top_z_mm - upper_spec.width_mm

    # 15, 16 - upper 40120 side beams above the base rails
    for side, x0 in zip(("left", "right"), upper.side_x_mm):
        instances.append(
            RigInstance(
                f"upper-beam-{side}",
                _part_key(upper.profile, upper.side_length_mm),
                _placed(
                    extrude_profile(upper.profile, upper.side_length_mm),
                    (x0, upper.side_y0_mm, upper_z_bottom),
                    *rail_frame,
                ),
            )
        )

    # 17 - upper front crossmember across the front (pedal-deck) end
    instances.append(
        RigInstance(
            "upper-front-crossmember",
            _part_key(upper.profile, upper.front_crossmember_length_mm),
            _placed(
                extrude_profile(upper.profile, upper.front_crossmember_length_mm),
                (
                    upper.front_crossmember_center_x_mm - upper.front_crossmember_length_mm / 2.0,
                    upper.front_crossmember_y0_mm,
                    upper.top_z_mm,
                ),
                *cross_frame,
            ),
        )
    )

    # 18, 19 - donor 4080 x 760 front uprights just in front of the chassis
    instances.extend(_upright_instances(params.front_uprights, "upright-front"))

    # 20..24 - second (donor) pedal deck, inverted-pedal overhead deck
    instances.extend(_second_deck_instances(params))

    # 25..42 - donor triple monitor stand uprights + head unit mounted behind them
    instances.extend(_monitor_stand_instances(params))

    # 43..46 - 3 mm plexiglass cable-channel panels between the stacked 40120 beams
    #          extended into tiled runs + vertical between-upright sheets
    instances.extend(_plexi_panel_instances(params))

    # rear corner 4080 uprights (top at the upper 40120 top, Z = 360)
    instances.extend(_upright_instances(params.rear_uprights, "upright-rear"))

    return instances


def build_assembly(params: RigParams | None = None) -> Compound:
    """Build the complete rig as one Compound of 73 located solids."""
    instances = build_instances(params)
    children = [inst.body for inst in instances]
    for child, inst in zip(children, instances):
        child.label = inst.name
    return Compound(children=children, label="Fortney Sim Rig")


def bom(params: RigParams | None = None) -> list[dict]:
    """Return a bill of materials for the rig (one row per unique part)."""
    params = params or VARIANTS[DEFAULT_VARIANT]
    counts: dict[str, int] = {}
    for inst in build_instances(params):
        counts[inst.part_key] = counts.get(inst.part_key, 0) + 1
    material = {
        "plate-side": "Aluminium 6061-T6, 10 mm plate",
        "plate-top": "Aluminium 6061-T6, 10 mm plate",
        "plate-wheel-mount": "Aluminium 6061-T6, 4 mm plate (approximate reference)",
        "bracket-wheel-mount": "Aluminium 6061-T6 bracket (approximate reference)",
        "plate-vesa-220": "Aluminium 6061-T6, 4 mm VESA plate (approximate reference)",
        "plate-monitor-clamp-left": "Aluminium 6061-T6, 6 mm tapered clamp plate (upstream v0.4.5)",
        "plate-monitor-clamp-right": "Aluminium 6061-T6, 6 mm tapered clamp plate (upstream v0.4.5)",
        "bracket-monitor-clamp-h": "Aluminium 6061-T6 bracket leg 26 x 24 x 4 (upstream v0.4.5)",
        "bracket-monitor-clamp-v": "Aluminium 6061-T6 bracket leg 26 x 4 x 24 (upstream v0.4.5)",
        "bolt-monitor-clamp": "Steel bolt head M9 x 8 (approximate)",
        "bolt-monitor-pivot": "Steel pivot bolt O12 x 96 (approximate)",
    }
    for key in counts:
        if key.startswith("plexi-"):
            material[key] = "Clear cast acrylic (plexiglass), 3 mm sheet"
    rows = []
    for key in sorted(counts):
        rows.append(
            {
                "part": key,
                "quantity": counts[key],
                "material": material.get(key, "Aluminium 6005A-T61 / 6105-T5 T-slot extrusion"),
            }
        )
    return rows


__all__ = [
    "DEFAULT_VARIANT",
    "RigInstance",
    "bom",
    "build_assembly",
    "build_instances",
    "build_parts",
]
