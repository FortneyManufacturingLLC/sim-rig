<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Fortney Sim Rig

<p align="center">
  <img src="docs/images/rig-iso.png" alt="Fortney Sim Rig: modified TK Racing Pro simulator cockpit built in build123d" width="920">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="Bodies: 85 solids" src="https://img.shields.io/badge/bodies-85%20solids-19457D?style=flat-square&labelColor=BCC4CC">
  <a href="https://fortneymanufacturingllc.github.io/sim-rig/"><img alt="Live 3D viewer" src="https://img.shields.io/badge/LIVE%203D%20VIEWER-Open%20in%20browser-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="LICENSE"><img alt="License: CERN-OHL-S-2.0" src="https://img.shields.io/badge/license-CERN--OHL--S--2.0-2F855A?style=flat-square&labelColor=BCC4CC"></a>
</p>

Fortney Manufacturing's working product repository for our **modified TK Racing Pro**
racing simulator cockpit, written in Python with
[build123d](https://build123d.readthedocs.io/) on the shared
[`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad) toolkit.

`sim-rig` is forked from the open-source reference reconstruction in
[`tk-racing-pro`](https://github.com/FortneyManufacturingLLC/tk-racing-pro). The baseline is
its `v0.4.0` reference (commit `63032bf`), carried here as the starting geometry and kept
pullable through the `upstream` git remote. Fortney's own modifications are layered on top
and listed in [`MODIFICATIONS.md`](MODIFICATIONS.md) and [Modifications](#modifications).

> **Unofficial, not affiliated with TK Racing.** This is an independent reconstruction
> and modification of a commercially available simulator cockpit. "TK Racing",
> "TK Racing Pro" and related marks belong to their respective owner and are used only to
> identify the baseline product. See [`TRADEMARKS.md`](TRADEMARKS.md).

## Interactive 3D viewer

**Live:** <https://fortneymanufacturingllc.github.io/sim-rig/>

Open [`docs/index.html`](docs/index.html) in a browser (works offline from disk; same file
is written to `exports/sim-rig-viewer.html`). It is the self-contained FortneyMFG
[`hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer) page with
one toggle per part group, explode slider, motion sliders, presets and click-to-inspect.

Orange nodes are the new Fortney / donor-chassis additions, gold is the donor second pedal
deck, blue is the donor triple monitor stand, cyan is the 3 mm plexiglass cable-run
enclosure, and dark nodes are the baseline chassis and carried-over Pro Rig superstructure.
Underneath is the eRacing-Lab **RS ULTIMATE Gen 2** 6-DOF motion kit, split into **30
motion-grouped viewer nodes**: bottom and upper extrusion frames, corner brackets, sliding
plates, four slick tyres, four suspension pucks, Omni Pod, pivot bridge, seven two-piece
actuators (4 vertical bodies + rods, 2 TL bodies + rods, 1 surge body + rod) and the
upper/lower mounts. It is viewer-only geometry (not included in the 85-solid CAD assembly,
BOM or STEP exports), vendored from the sibling `../rs-ultimate` repo at `2b93f1d` into
`src/rs_ultimate/` and placed at RS origin `(290, 725, -300)` (rig base underside at RS
Z 300, room floor at rig Z **-300**). The viewer's **6-DOF motion & actuator spacing**
panel drives `tools/motion.js` (adapted from `rs-ultimate` to the sim-rig frame): drag
heave, pitch, roll, surge, sway, yaw and the two vertical-actuator spacing sliders to move
the rig and watch its clearance to the sidecar. Every rig, seat and monitor node rides
with the rig; the sidecar and subwoofer stay fixed on the floor.

The rig also carries the ported `tk-racing-pro` **seat area** (viewer-only, riding with the
rig): two 4040 x 500 **seat rails** with 12 corner brackets (`seat_rails`), the forward
U **pull handle**, and two **seat sliders** linked by a V-shaped front release bar
(`seat_sliders`; together X 6..574, Y 0..550, Z 120..220).

A static **Sim-Rig-Sidecar** sits on the floor to the left (`sidecar_frame`, `rack_plate`,
`shelf_rails`, `sidecar_plexi`, `slide_rails`, `torrent_body`, `torrent_glass`): a 24.0"
wide raw-silver 1530 frame (54.4" long x 27.0" tall), two laser-cut rear rack plate
strips, angle server shelf rails, 3 mm clear plexi, 28.7" PC slide rails and the footless
Fractal Design Torrent TG at the top. It spans X -953.6..-338.0, Y 145.1..1533.0,
Z -300..385.8; its right face X -338.0 is **10 mm clear** of the rig's swept left reach
(X -328.0; recomputed -327.82 for the current mount, 0.2 mm margin) over the full 6-DOF
motion range at the default 752 x 1020 mm actuator spacing. The sidecar package's old
-325.5 constant was measured for the earlier -220 mount; the viewer shifts the sidecar
2.5 mm further left. Widening `spanX` beyond 752 mm moves the left actuators outward
toward the sidecar, so the 10 mm clearance applies at default spacing.
The old wheel and monitor upright pairs are merged into one **shared pair of 4080 x 1210
uprights** at Y 800..880 (X -40..0 / 580..620, Z 0..1210) carrying both the wheel mount
and the monitor head. The head is mounted on the uprights' **front face** above the wheel
mount (beam Y 760..800; centre monitor Y 643.5..695.2, in line with the wheel plate
Y 670..750). Three **LG 27GP83B-B** monitors are mounted as viewer-only geometry
(`monitor_shells`, `monitor_screens`, `monitor_accents`): each plate sits **2 in (50.8 mm)**
in front of the aluminium extrusion (undrawn mount stack = empty space), each monitor back
sits **10 mm** off the plate face on spacers for cables, and the side arms / clamp plates /
VESA plates are repositioned to **45 deg** so the side monitors' front inner corners just
touch the centre monitor. The monitor model is vendored from the sibling `../lg-27gp83b`
repo at `e5a15c3` into `src/lg_27gp83b/`.
A **fourth LG 27GP83B-B** (`top_monitor_shells`, `top_monitor_screens`,
`top_monitor_accents`, viewer-only, no mount modeled yet) is flipped **upside down** in
its own plane (thick 20.35 mm chin/bezel at the top, thin 8.24 mm bezel at the bottom) and
anchored with its **bottom edge on the centre monitor's top front edge** at
**(290, 643.5, 1242.4) mm**. Its screen-plane centre therefore moves back with the tilt to
(290, 558.87, 1403.98) mm, and it is pitched **27.6 deg down** so its screen-centre
normal still passes through the lower array's convergence point at
**(290, -97.9, 1060) mm**. Its body spans X -17.1..597.1, Y 474.25..686.56,
Z 1242.4..1584.95; the bottom edge is aligned in both Y and Z with the top front edge of
the centre monitor.

A black **RSL Speedwoofer 10S MKII** (381 x 441 x 394 mm, grille off) sits on the room floor
just right of the motion platform, front flush with the platform front edge (Y = 1420) and
15 mm clear of its right edge (min X = 855), feet on the same floor plane as the RS
platform underside (Z = **-300**, body Z -300..93.7). Its driver is aimed 45 deg
diagonally back toward the seat (-X/-Y); the rear port/amp faces outboard/forward into
open room. It is viewer-only geometry vendored from the sibling
`../rsl-speedwoofer-10s-mkii` repo at `ca50469` into `src/rsl_10s_mkii/`.
The full viewer scene is **2362.3 x 1533 x 1885.0 mm** (X -953.6..1408.74, Y 0..1533,
Z -300..1584.95).
Presets: **Rebuild concept - rig + seat area + sidecar + motion**, **Sidecar + rig + motion
platform**, **Cable-run plexi only**, **Monitor stand + lower monitors**, **Second pedal
deck only**, **Existing Pro Rig + seat area + RS motion**, **Base only**, **Rebuild on RS
ULTIMATE Gen 2**, **Monitors on stand (45 deg) + top monitor**, **Subwoofer + motion
platform**, and motion jumps **Pose: full lean back (8.4 deg)**, **Pose: heave up (+75 mm)**,
**Pose: yaw right (10 deg)**, **Spacing: 826 x 1100 mm (max)** and **Spacing: 684 x 1020 mm
(min)**.

Regenerate the viewer after geometry changes:

```powershell
uv run python tools/generate_viewer_models.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

## Modifications (status)

The rig is now **85 solids / 22 unique parts**, envelope **1741.46 x 1530 x 1210 mm**
(X -580.73..1160.73, Y 0..1530, Z 0..1210), total volume **33,047,170.98 mm cubed**
(viewer with the three-monitor lower array reaches Z 1242.4 mm, the flipped fourth top
monitor reaches Z 1584.95 mm, the RS platform / sidecar / subwoofer reach down to
Z -300 mm; the full viewer scene envelope is **2362.3 x 1533 x 1885.0 mm**, X
-953.6..1408.74, Y 0..1533). The shared uprights replace the old 4080 x 760 wheel uprights
and the separate 4080 x 1210 monitor uprights; the four vertical plexi sheets that used to
fill the gap between them are no longer needed. The width is set by the side arm outboard
ends after the arm/pivot repositioning for the 45 deg monitor array. The monitor head was
refreshed from `tk-racing-pro` v0.4.5 (plan-traced clamp plates, 1250 mm middle beam);
newer upstream work since `c5e6fcd` is the seat area (M-018), now ported. The eRacing-Lab
RS ULTIMATE Gen 2 platform is propagated as 30 motion-grouped viewer nodes via vendored
`src/rs_ultimate/` @ `2b93f1d` (mounted at RS Z 300, floor Z -300) and driven by the
6-DOF + spacing sliders (M-019). Three LG 27GP83B-B monitors plus the flipped fourth top
monitor are modeled in the viewer via vendored `src/lg_27gp83b/` @ `e5a15c3`; the top
monitor placement is solved but its mount is not modeled yet. The seat hardware is
viewer-only (ported from `tk-racing-pro` @ `03fd3ae`, M-018), and the Sim-Rig-Sidecar is
included as seven static viewer nodes via vendored `sim-rig-sidecar` @ `1d6396b` +
`fractal-torrent` @ `39f40fe` (M-020). The rig CAD model / BOM / STEP exports remain 85
solids / 22 unique parts; viewer-only additions do not change them.

| ID | Area | Change | Status |
|---|---|---|---|
| M-001 | Existing uprights | Keep the two Pro Rig 4080 x 760 uprights about where they are (X -40..0 / 580..620, Y 800..880, Z 0..760) | done |
| M-002 | Shifter mount | Do not carry over the 4080 side arm / 4040 support leg / top plate | done |
| M-003 | Existing superstructure | Carry over the Pro Rig wheel mount plate + two approximate side brackets (from the reference accessory models) | done |
| M-004 | Upper 40120 frame | Add donor 40120 x 1450 side beams directly above the base rails (X 0..40 / 540..580, Z 240..360, top at 360) + donor 40120 x 500 front crossmember (Y 1410..1450, Z 240..360); donor middle/rear crossmembers omitted to clear the seat | done |
| M-005 | Front uprights | Add donor 4080 x 760 uprights just in front of the chassis (X -40..0 / 580..620, **Y 1450..1530**, Z 0..760) so they are clear of the pedal deck | done |
| M-008 | Second pedal deck | Re-use the donor's pedal deck as a second overhead deck above the top beams: flipped 180 degrees about Z, tilted 15 degrees with the seat-facing edge raised; the lowest side-plate bolt slot (canonical U=40, V=80, lower arc centre of the 30 mm vertical slot) is aligned with the upper beam's topmost side-face T-slot centreline at Z = 340, lowering the deck 32.5 mm from the old floating position (spans Y 1056.6..1443.9, Z 327.5..509.8; crossbars clear the Z = 360 beam top by ~9 mm) | Mount pedals inverted under the deck at a bolted height, without floating in space | done |
| M-009 | Monitor stand | Add the donor triple monitor stand (no feet): two 4080 x 1210 uprights 80 mm behind the wheel uprights' rear face in the same X lanes and orientation (X -40..0 / 580..620, Y 960..1040, Z 0..1210), and the triple head mounted behind them instead of between them. Head refreshed from upstream v0.4.5: 4080 x 1250 middle beam (X -335..915, Y 1040..1080, Z 1020..1100), tapered left/right clamp plates (6 mm; left top Z 1100..1106, right bottom Z 1008..1014), 8 corner brackets + 8 clamp bolts, centre 220 mm VESA plate on driver face, two 4080 x 580 arms pivoting at the plate corners (X 290 +/- 730, Y 910, 20 deg outboard of straight back) with O12 x 96 pivot bolts, outer 220 mm VESA plates parallel to arms, 1829 mm across swung arms | Move the monitor stand back 80 mm; pull the accurate v0.4.5 monitor mount from `tk-racing-pro` | done |
| M-010 | Plexi cable-channel panels | Add 3 mm clear plexiglass panels enclosing the gap between the stacked 40120 beams on each side (outer + inner sheet per side: X -3..0, 40..43, 537..540, 580..583; Z 80..280). Each beam panel is 200 mm tall (120 mm beam gap + 40 mm overlap onto each beam) with bolt holes at the overlap centroids aligned to the first side-face T-slots of the lower rail (Z = 100) and upper beam (Z = 260) | Hide cables in the 40 mm wide x 120 mm high cavity between the outer/inner sheets | done |
| M-011 | Cable-run enclosure | Extend the plexi into tiled cable-run enclosure (28 sheets): outer beam-gap runs from rear upright to wheel upright (Y 80..800: 4 x 160 + 1 x 80 panel per side), inner beam-gap runs from rear upright to floor pedal-deck front edge (Y 80..1090: 6 x 160 + 1 x 50 per side); vertical sheets between wheel and monitor uprights (Y 840..1000 = 80 gap + 40 overlap each upright): outer sheets floor to Z = 760 (5 x 2 holes each), inner sheets from top of upper 40120 (Z = 360) to Z = 760 (3 x 2 holes each); left/right outer X -43..-40 and 620..623, inner X 0..3 and 577..580 | Enclosed 40 mm cable runs along the beams and up between the wheel and monitor uprights; inside/outside surfaces available for electronics mounting | done |
| M-006 | Rear supports | Model the rear corner supports as 2 x 4080 x 360 uprights in the same external X lanes and orientation as the wheel uprights, Y 0..80, Z 0..360 (top flush with upper 40120 top) | Complete the six supports under the upper 40120 side beams | done |
| M-007 | Pedal deck | Minor floor pedal-deck position change; geometry otherwise unchanged for now | planned |

Full register and rationale: [`MODIFICATIONS.md`](MODIFICATIONS.md).

## What is in the rig

| Part key | Qty | Envelope (mm) | Volume each (mm³) | Where it goes |
|---|---:|---|---:|---|
| `extrusion-40120-1450` | 4 | 40 x 120 x 1450 | 2,694,659.11 | 2 base side rails (Z 0..120) + 2 upper side beams (Z 240..360) |
| `extrusion-40120-500` | 4 | 40 x 120 x 500 | 929,192.80 | 3 base crossmembers (Y = 20, 470, 1430; Z 0..120) + 1 upper front crossmember (Y 1410..1450; Z 240..360) |
| `extrusion-4040-580` | 4 | 40 x 40 x 580 | 386,299.18 | 2 floor deck crossbars + 2 in the second pedal deck |
| `extrusion-4080-360` | 2 | 40 x 80 x 360 | 454,415.36 | Rear corner uprights (Y 0..80, Z 0..360, top flush with upper 40120 top) |
| `extrusion-4080-760` | 2 | 40 x 80 x 760 | 959,321.32 | 2 donor front uprights (Y 1450..1530) only; old wheel uprights replaced by shared pair |
| `plate-side` | 4 | 360 x 160 x 10 | 217,661.19 | 2 floor deck side plates + 2 second-deck side plates |
| `plate-top` | 2 | 600 x 360 x 10 | 1,924,564.60 | Floor deck top plate + second-deck top plate |
| `plate-wheel-mount` | 1 | 580 x 160 x 4 | 262,434.04 | Existing Pro Rig wheel mount plate, approximate reference (Z 580..740) |
| `bracket-wheel-mount` | 2 | 12 x 116 x 105 | 146,160.00 | Approximate wheel-mount brackets to the existing uprights |
| `extrusion-4080-1210` | 2 | 40 x 80 x 1210 | 1,527,340.52 | Shared wheel + monitor uprights (X -40..0 / 580..620, Y 800..880, Z 0..1210) |
| `extrusion-4080-1250` | 1 | 40 x 80 x 1250 | 1,577,831.11 | Upstream v0.4.5 monitor middle beam on shared uprights' front face (Y 760..800, Z 1020..1100, X -335..915) |
| `extrusion-4080-580` | 2 | 40 x 80 x 580 | 732,113.64 | Monitor side arms, pivoting at X = 290 +/- 730, Y 910, 20 deg outboard of straight back |
| `plate-vesa-220` | 3 | 220 x 220 x 4 | 174,449.21 | Donor VESA 100/200 monitor plates (centre + 2 side, side plates parallel to arms) |
| `plate-monitor-clamp-left` | 1 | 175.3 x 120.8 x 6 | 75,957.28 | Upstream v0.4.5 tapered clamp plate, top-left of beam (Z 1100..1106) |
| `plate-monitor-clamp-right` | 1 | 175.3 x 120.8 x 6 | 75,957.28 | Upstream v0.4.5 tapered clamp plate, bottom-right of beam (Z 1008..1014) |
| `bracket-monitor-clamp-h` | 8 | 26 x 24 x 4 | 2,496.00 | Corner bracket horizontal legs |
| `bracket-monitor-clamp-v` | 8 | 26 x 4 x 24 | 2,496.00 | Corner bracket vertical legs |
| `bolt-monitor-clamp` | 8 | O9 x 8 | 508.94 | Clamp bolt heads/studs |
| `bolt-monitor-pivot` | 2 | O12 x 96 | 10,857.34 | Arm pivot bolts (Z 970..1066) |
| `plexi-panel-200x160x3` | 20 | 3 x 160 x 200 | 95,601.80 | 3 mm plexiglass beam-gap panels: 4 outer + 6 inner per side, four Ø6.5 holes each |
| `plexi-panel-200x80x3` | 2 | 3 x 80 x 200 | 47,601.80 | Outer beam-gap filler panels against the wheel uprights, four Ø6.5 holes each |
| `plexi-panel-200x50x3` | 2 | 3 x 50 x 200 | 29,800.90 | Inner beam-gap filler panels against the floor pedal deck, two Ø6.5 holes each |

- **Base frame (unchanged baseline)** - two 1450 mm `40120` side rails (X 0..40 and
  540..580) tied by three 500 mm `40120` crossmembers at Y = 0..40, 450..490 and
  1410..1450. Everything below Z = 120 stays as captured.
- **Pedal deck (unchanged baseline)** - two 10 mm `plate-side` plates at X = -10..0 and
  580..590, Y = 1090..1450, Z = 0..160; one 10 mm `plate-top` (600 x 360 mm) at
  Z = 160..170; two true 40 x 40 `4040` crossbars under it at Y = 1110 and 1430,
  Z = 120..160. Position adjustment is a later change (M-007).
- **Shared wheel + monitor uprights (replaces both old pairs)** - two `4080` x 1210
  uprights at X = -40..0 and 580..620, Y = 800..880, Z = 0..1210 carry the trapezoid wheel
  mount plate (X 0..580, Z 580..740, Y 670..750) + brackets on their lower front face and
  the monitor head above. The shifter side arm is removed (M-002).
- **Upper 40120 frame (new)** - two `40120` x 1450 upper side beams directly above the
  base rails at X = 0..40 and 540..580, Y = 0..1450, Z = 240..360 (top at 360), joined at
  the front (pedal-deck) end by one `40120` x 500 crossmember at Y = 1410..1450,
  Z = 240..360. Only that front crossmember is kept; the donor's two other crossmembers
  are omitted because they would run through the seat.
- **Donor front uprights (new)** - two `4080` x 760 uprights just in front of the chassis,
  X = -40..0 and 580..620, Y = 1450..1530, Z = 0..760. They sit fully in front of the
  floor pedal deck (which ends at Y = 1450) so they no longer interfere with it.
- **Second pedal deck (new, inverted pedals)** - the donor chassis pedal deck re-used as
  a second overhead deck: same five-part assembly (2 `plate-side` + `plate-top` +
  2 `4040` x 580 crossbars). Flipped 180 degrees about Z, tilted 15 degrees about X with
  the seat-facing edge raised; lowered 32.5 mm from its old floating position so the lower
  arc centre of its lowest side-plate bolt slot (the 30 mm vertical slot at deck U=40,
  V=80) aligns with the upper beam's topmost side-face T-slot at Z = 340. It spans roughly
  Y 1057..1444 and Z 327.5..509.8; the crossbars clear the Z = 360 beam top by ~9 mm and
  the side plates overlap the upper beams from Z 327.5..360, bolting into the T-slot.
- **Monitor head (v0.4.5, now front-mounted on the shared uprights)** - `4080` x 1250
  middle beam at X -335..915, Y 760..800, Z 1020..1100 (on the front face of the shared
  uprights, above the wheel mount); centre 220 mm VESA plate 2 in ahead (Y 705.2..709.2,
  Z 950..1170); tapered 6 mm clamp plates (left top Z 1100..1106, right bottom
  Z 1008..1014) with 8 corner brackets + 8 clamp bolts; two 580 mm side arms pivoting at
  X = 290 +/- 513.64, Y 630, swung **45 deg**, with O12 x 96 pivot bolts; outer 220 mm VESA
  plates at (-279.30, 471.39) / (859.30, 471.39), Z 950..1170. The side plates slide
  t = 151.51 mm from the pivot along the arms (246.51 mm from the inboard end); side clamp
  plates/brackets move inward 216.36 mm.
- **Monitors (viewer-only)** - three LG 27GP83B-B panel heads (614.2 x 364.8 x 51.7 mm,
  VESA 100x100) vendored from `../lg-27gp83b` @ `e5a15c3` into `src/lg_27gp83b/`.
  Centre monitor Y 643.5..695.2 (screen front 643.5, back 695.2) lines up with the wheel
  plate Y 670..750; all monitors stay ahead of the shared uprights at Y = 800. Side
  monitors are yawed 45 deg and their front inner corners touch the centre monitor front
  corners at (-17.1, 643.5) / (597.1, 643.5). Each VESA plate is held 2 in (50.8 mm) off
  its aluminium extrusion (mount stack left as empty space) and each monitor back sits
  10 mm off the plate face on cable spacers.
- **Fourth monitor (viewer-only, placement only)** - a fourth LG 27GP83B-B is flipped
  **upside down in its own plane** so its thick 20.35 mm chin/bezel is at the top and its
  thin 8.24 mm bezel is at the bottom; the active glass therefore sits low in the panel
  (screen centre Z 1398.74 vs body centre Z 1413.68 mm). It is stacked above the centre
  monitor with its **bottom edge on the centre monitor's top front edge** at
  **(290, 643.5, 1242.4) mm** (`top_monitor_gap_mm = 0`, same screen-plane Y and top-edge
  Z as the centre monitor). To keep the lowest edge there while tilting, its screen-plane
  centre moves back with the tilt to (290, 558.87, 1403.98) mm. It is pitched 27.64 deg down
  so its screen-centre normal still passes through the point where the three lower monitor
  normals converge, (290, -97.9, 1060) mm. Its body occupies X -17.1..597.1,
  Y 474.25..686.56, Z 1242.4..1584.95 mm. Only the monitor placement is modeled; there is
  no bracket, arm or VESA mount for it yet. Viewer nodes `top_monitor_shells` /
  `top_monitor_screens` / `top_monitor_accents`, toggled together by `show_top_monitor`.
- **Plexiglass cable-run enclosure (new)** - 24 sheets of 3 mm clear plexiglass for the
  40 mm beam-gap cavity (the four old vertical between-upright sheets are removed because
  the upright pairs are merged):
  - Beam-gap panels are 200 mm tall (Z 80..280) and overlap the lower rail and upper beam
    by 40 mm. Per side the **outer** face runs from the rear upright face (Y 80) to the
    shared upright (Y 800): 4 x 160 mm + 1 x 80 mm panels. The **inner** face runs from
    Y 80 to the front edge of the floor pedal deck (Y 1090): 6 x 160 mm + 1 x 50 mm
    panels. X lanes: -3..0 outer-left, 40..43 inner-left, 537..540 inner-right,
    580..583 outer-right. Bolt holes sit 20 mm in from panel ends and at Z = 100 / 260
    (first side-face T-slots of lower rail / upper beam). The 40 mm space between each
    outer/inner pair is an enclosed cable run and electronics-mounting surface.
- **Rear supports (done)** - two `4080` x 360 uprights in the rear outer corners,
  X -40..0 and 580..620, Y 0..80, Z 0..360 (top flush with the upper 40120 top; 80 mm
  deep in Y like the other uprights). Together with the existing and front pairs they
  carry the upper 40120 beams at six points. Rear supports are still planned to be
  extended/modified only if the design needs it.
- **Seat area (viewer-only, ported from `tk-racing-pro` @ `03fd3ae`)** - two 4040 x 500
  seat rails at X 40..80 / 500..540, Y 0..500, Z 120..160 with 12 corner brackets
  (`seat_rails`, 14 solids, overall X 6..574, Y 0..519, Z 120..160); a forward-sticking
  12 mm U pull handle on two pivot blocks (crossbar at Y 544, Z 204; overall X 76..504,
  Y 412..550, Z 184..220); and two telescoping seat sliders with a V-shaped front release
  bar (`seat_sliders` = 10 slider solids + 17 handle solids; overall X 38..542,
  Y 65..476.5, Z 159.5..182 for the sliders, X 38..542, Y 65..550, Z 159.5..220 with the
  handle). Both nodes ride with the rig in the motion sliders. Not in the CAD BOM/STEP yet.
- **RS ULTIMATE Gen 2 motion platform (viewer-only)** - vendored `../rs-ultimate` @
  `2b93f1d`; 53 mechanical solids (electronics omitted) split into 30 nodes: bottom_frame,
  upper_frame, corner_brackets, sliding_plates, slick_tire_fl/fr/rr/rl, suspension_puck_fl/fr/rr/rl,
  omni_pod, pivot_bridge, vertical_actuator_body_fl/fr/rr/rl, vertical_actuator_rod_fl/fr/rr/rl,
  tl_actuator_rear_body/rod, tl_actuator_front_body/rod, surge_actuator_body/rod,
  actuator_upper_mounts, actuator_lower_mounts. RS origin is at (290, 725, -300): the rig
  base underside sits at RS Z 300 and the platform underside = room floor at rig Z -300.
  Static RS parts are bottom frame, corner brackets, sliding plates and lower mounts; the
  rest move via `tools/motion.js` (heave ±75, pitch ±8.4, roll ±11.4 at default spacing,
  surge/sway ±50, yaw ±10, spacing 684-826 x 1020-1100 mm). Rig, seat and monitor nodes use
  the "rig" group; sidecar and subwoofer stay static.
- **Sim-Rig-Sidecar (viewer-only, static)** - vendored `../sim-rig-sidecar` @ `1d6396b`
  and `../fractal-torrent` @ `39f40fe`; 7 nodes: `sidecar_frame` (14 extrusions, 24.0 x
  54.4 x 27.0 in), `rack_plate` (2 strips), `shelf_rails`, `sidecar_plexi` (3 panels),
  `slide_rails` (2), `torrent_body` (116 solids), `torrent_glass` (2). World origin
  (-950.6, 148.24, -300); overall bbox X -953.6..-338.0, Y 145.065..1533.0, Z -300..385.8.
  Right face X -338.0 leaves 10 mm to the recomputed swept left reach X -327.9
  (`sim_rig.sidecar.SIDECAR_SWEPT_LEFT_X_MM = -328.0`) at the default 752 x 1020 mm
  actuator spacing. The sidecar package's -325.5 constant was for the old -220 mount;
  the viewer shifts the sidecar 2.5 mm left. Widening `spanX` moves the left actuators
  outward toward the sidecar, so the 10 mm clearance applies at default spacing.
- Fasteners, brackets and T-nuts are not modelled. Seat setup stays as on the real rig
  (not part of the baseline chassis model).

Eight of the ten baseline chassis bodies still match the Fusion capture 1:1 (worst
per-body volume deviation 2.1e-7 relative, worst bounding-box deviation 0.0001 mm). The
two 4040 deck crossbars intentionally use the corrected true 40 x 40 mm section; the
Fusion capture had them at 96.731 % scale. The two early-draft transducer mounting plates
are removed in `tk-racing-pro` v0.4.0 and are not part of the baseline.

## Fork / upstream workflow

`sim-rig` is a product fork of `tk-racing-pro`: it carries its own commit history and
takes reference updates on demand. The `upstream` remote points at the local reference
checkout (`C:/dev/tk-racing-pro`; push disabled). Latest upstream fetch includes
`v0.4.5` (`64a6e5a`); its monitor stand head geometry is now pulled into `sim-rig`.

```powershell
git fetch upstream --tags
# inspect / cherry-pick or copy reference updates deliberately
git log --oneline upstream/main
```

When the GitHub repository is reachable, point `upstream` at
`https://github.com/FortneyManufacturingLLC/tk-racing-pro.git`. The baseline currently
carried here is `tk-racing-pro` `v0.4.0` (`63032bf`).

## Reusable extrusion profiles

[`profiles.py`](src/sim_rig/profiles.py) provides three 40-series T-slot profiles with any
cut length:

```python
from sim_rig.profiles import profile_4040, profile_4080, profile_40120

leg   = profile_4040(580)     # 40 mm square section, 580 mm long
beam  = profile_4080(760)     # 80 x 40 mm, 760 mm long
rail  = profile_40120(1450)   # 120 x 40 mm, 1450 mm long
```

Each builder returns one build123d `Part` whose cross-section lies in XY with its lower
left corner at the origin and whose length runs along +Z from `0` to `length_mm`.

| Profile | Section (mm) | Slots | Section area (mm²) | Used in rig |
|---|---|---:|---:|---|
| `4040` | 40 x 40 | 4 | 666.033071 | Yes - 2 deck crossbars |
| `4080` | 80 x 40 | 6 | 1,262.264889 | Yes - 4 uprights |
| `40120` | 120 x 40 | 8 | 1,858.385596 | Yes - 4 + 4 beams/crossmembers |

## Plates and superstructure parts

- [`plates.py`](src/sim_rig/plates.py): `build_side_plate()` and `build_top_plate()` -
  the two baseline chassis plate designs.
- [`superstructure.py`](src/sim_rig/superstructure.py): `build_wheel_mount_plate()` and
  `build_wheel_mount_bracket()` - approximate reference models carried from
  `tk-racing-pro`, not for fabrication.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11+ (3.13 recommended).

```powershell
uv sync
uv run pytest -q
uv run python -m sim_rig.export
uv run python tools/generate_viewer_models.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

`exports/` and the viewer assets are committed: the `CAD` workflow reruns the export and
fails if the committed STEP or JSON files are stale.

```python
from sim_rig import build_assembly, build_instances, profile_4080

rig = build_assembly()             # 85-solid Compound in the assembly frame
bodies = build_instances()         # placed bodies with names and part keys
member = profile_4080(750)         # any length, local frame
```

Assembly frame: +X across the rig, +Y from the seat end toward the pedal deck (Y = 1450),
+Z up, origin at the seat-end left-bottom corner of the base frame.

## Exports

| File | What it is |
|---|---|
| `exports/sim-rig.step` | Complete 85-solid rig assembly |
| `exports/parts/<part-key>.step` | One STEP per unique part (22 files) |
| `exports/metrics.json` | Volume, area, bounding box and solid count for the assembly and each part |
| `exports/bom.json` | Bill of materials with quantities and materials |
| `docs/index.html` | Self-contained interactive 3D viewer (GitHub Pages artifact) |
| `exports/sim-rig-viewer.html` | Copy of the interactive 3D viewer |

## Repository layout

| Path | What it is |
|---|---|
| `MODIFICATIONS.md` | Register of Fortney changes against the `tk-racing-pro` baseline |
| `src/sim_rig/params.py` | Every dimension as data: profiles, plates, superstructure, layout |
| `src/sim_rig/profiles.py` | Reusable 4040 / 4080 / 40120 extrusion builders |
| `src/sim_rig/profile_sections.py` | Measured 2-D cross-sections of the vendor profiles |
| `src/sim_rig/plates.py` | The two baseline aluminium chassis plate builders |
| `src/sim_rig/superstructure.py` | Wheel mount plate + brackets carried from the reference Pro Rig |
| `src/sim_rig/model.py` | Placement of all 85 bodies + BOM |
| `src/rs_ultimate/` | Vendored first-party RS ULTIMATE Gen 2 reference CAD package (`../rs-ultimate` @ `2b93f1d`) used by the viewer generator for the 30 motion-grouped platform nodes |
| `src/lg_27gp83b/` | Vendored first-party LG UltraGear 27GP83B-B panel-head reference CAD package (`../lg-27gp83b` @ `e5a15c3`) used by the viewer generator for the three-monitor array and fourth top monitor |
| `src/rsl_10s_mkii/` | Vendored first-party RSL Speedwoofer 10S MKII reference CAD package (`../rsl-speedwoofer-10s-mkii` @ `ca50469`) used for the front-right floor subwoofer |
| `src/sim_rig_sidecar/` | Vendored first-party Sim-Rig-Sidecar package (`../sim-rig-sidecar` @ `1d6396b`) used for the 7 static sidecar nodes |
| `src/fractal_torrent/` | Vendored first-party Fractal Design Torrent package (`../fractal-torrent` @ `39f40fe`) used by the sidecar's footless Torrent TG |
| `src/sim_rig/seat.py` | Seat rails, corner brackets, forward U pull handle and seat sliders ported from `tk-racing-pro` @ `03fd3ae` |
| `src/sim_rig/sidecar.py` | World placement of the sidecar on the Z -300 room floor |
| `tools/motion.js` | 6-DOF + actuator-spacing motion driver adapted from `rs-ultimate` @ `2b93f1d` to the sim-rig frame |
| `src/sim_rig/export.py` | Regenerates `exports/` (STEP, metrics, BOM) |
| `tools/generate_viewer_models.py` | Builds `models/sim-rig.glb` from build123d for the viewer |
| `viewer.json` | Shared hardware-viewer manifest (44 controls, 56 layers, 15 presets, 8 motion sliders, explode) |
| `models/sim-rig.glb` | GLB asset for the viewer |
| `tests/` | Profile, plate, superstructure, assembly, reference and viewer tests |
| `reference/fusion-v1.0/Sim Rig.step` | Untouched Fusion 360 capture of the baseline (verification fixture only) |
| `docs/images/` | Rendered views of the generated assembly |

## Customising

- Change a dimension: edit the matching dataclass in [`params.py`](src/sim_rig/params.py),
  add a row to [`MODIFICATIONS.md`](MODIFICATIONS.md), then run
  `uv run python -m sim_rig.export`, regenerate the viewer and commit the outputs.
- Call a profile or plate builder directly, e.g. `profile_4080(750)` or
  `build_side_plate(SidePlateParams(thickness_mm=12.0))`.
- If a helper becomes useful to another product, promote it into `fortney-cad` per house
  style and pin the new tag here.

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- Original CAD reconstruction, Fortney modifications and outputs (`exports/`, geometry
  source `profile_sections.py`, `profiles.py`, `plates.py`, `superstructure.py`,
  `model.py`, `params.py`, `reference/`, `models/`): **CERN-OHL-S-2.0** (`LICENSE`,
  `LICENSES/CERN-OHL-S-2.0.txt`). The underlying TK Racing Pro design is not owned by
  Fortney Manufacturing LLC; see [`NOTICE`](NOTICE) and
  [`COMMERCIAL_LICENSING.md`](COMMERCIAL_LICENSING.md).
- Python software (`export.py`, `tools/`, tests, workflows): **GPL-3.0-only**
  (`LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, `MODIFICATIONS.md`, policy documents, rendered images,
  viewer page): **CC-BY-SA-4.0** (`LICENSES/CC-BY-SA-4.0.txt`)

See [`NOTICE`](NOTICE), [`TRADEMARKS.md`](TRADEMARKS.md),
[`GOVERNANCE.md`](GOVERNANCE.md), [`CONTRIBUTING.md`](CONTRIBUTING.md),
[`SECURITY.md`](SECURITY.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
