<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Fortney Sim Rig

<p align="center">
  <img src="docs/images/rig-iso.png" alt="Fortney Sim Rig: modified TK Racing Pro simulator cockpit built in build123d" width="920">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="Bodies: 78 solids" src="https://img.shields.io/badge/bodies-78%20solids-19457D?style=flat-square&labelColor=BCC4CC">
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

Orange nodes are the new Fortney / donor-chassis additions, blue is the donor triple
monitor stand, cyan is the 3 mm plexiglass cable-run enclosure, and dark nodes are the
baseline chassis and carried-over Pro Rig superstructure. The former gold overhead second
pedal deck is removed. Underneath is the eRacing-Lab **RS ULTIMATE Gen 2** 6-DOF motion kit, split into **30
motion-grouped viewer nodes** (bottom + upper extrusion frames, corner brackets, sliding
plates, 4 slick tyres, 4 suspension pucks, Omni Pod, pivot bridge, 7 two-piece actuators
and the upper/lower mounts). It is viewer-only geometry (not in the 78-solid CAD assembly,
BOM or STEP exports), vendored from `../rs-ultimate` @ `2b93f1d` into `src/rs_ultimate/`
and mounted at the shifted sim-rig RS origin **`(290, 550, -300)`**: the rig slid **175 mm
forward** on the motion setup so the rear vertical actuators sit at **Y 40**, centred on
the rear 4080 uprights (Y 0..80), and stay fixed. The **6-DOF motion & front actuator
position** panel drives `tools/motion.js` (adapted to the sim-rig frame): heave, pitch,
roll, surge, sway, yaw, a **Front actuator Y** slider (default **1060**, range
**1060..1410 mm**; 1410 is the front upright centreline), and front-pair left/right
spacing `spanX` (684..826). Only the front vertical actuator pair, its pucks, slick rings
and rods move; the rear pair stays bolted at Y 40. The stock D beams support the front
pucks only up to about Y 1100, so above that the front pucks/slick rings overhang the D
beam. Pitch/roll travel follows the front-arm distance. Every rig, seat, V3I pedal and
monitor node rides with the rig; the sidecar and subwoofer stay fixed on the floor.

The rig also carries the ported `tk-racing-pro` **seat area** (viewer-only, riding with the
rig): two 4040 x 500 **seat rails** with 12 corner brackets (`seat_rails`), the forward
U **pull handle**, and two **seat sliders** linked by a V-shaped front release bar
(`seat_sliders`; together X 6..574, Y 0..550, Z 120..220).

A static **Sim-Rig-Sidecar** sits on the floor to the left (`sidecar_frame`, `rack_plate`,
`shelf_rails`, `sidecar_plexi`, `slide_rails`, `torrent_body`, `torrent_glass`): a 24.0"
wide raw-silver 1530 frame (54.4" long x 27.0" tall), two laser-cut rear rack plate
strips, angle server shelf rails, 3 mm clear plexi, 28.7" PC slide rails and the footless
Fractal Design Torrent TG at the top. It spans X **-988.1..-372.5**, Y 65.1..1453.0,
Z -300..385.8; it was pulled back 80 mm with the new rig front (frame front Y 1450,
rack/plexi to Y 1453). With the rig slid forward on the motion setup, the recalculated
swept left reach at default mounts (front actuator Y 1060, spanX 752) is **-362.41 mm**
(rounded to -362.5), so the sidecar's right face X **-372.5** leaves **10 mm clearance**
(shifted 34.5 mm further left than the previous -328.0 setting). Moving `frontY` forward
or widening `spanX` increases the swept reach, so the 10 mm clearance applies at default
mounts.

The old wheel and monitor upright pairs are merged into one **shared pair of 4080 x 1210
uprights** at Y 800..880 (X -40..0 / 580..620, Z 0..1210) carrying both the wheel mount
and the monitor head. The **wheel mount** plate + brackets are tilted **up 10 deg** about
the plate centre (X 290, Y 678, Z 660) and shifted 1 mm toward the driver; the plate top is
at Z 739.1 and the brackets sit 0.34 mm clear of the uprights. The **monitor head** moved
**back 120 mm** so its 4080 x 1250 middle beam is behind the uprights again (beam Y 880..920,
Z 881.53..961.53). The four monitors were dropped so the lower monitors' physical bottom
edge is at **Z 739.13 = wheel-mount top** (centre monitor Y 763.5..815.2, Z 739.13..1103.93).
Three **LG 27GP83B-B** monitors are mounted as viewer-only geometry (`monitor_shells`,
`monitor_screens`, `monitor_accents`): each plate sits **2 in (50.8 mm)** off the
extrusion (undrawn mount stack), each monitor back sits **10 mm** off the plate face on
cable spacers, and the side arms/VESA plates are at **45 deg** with touching front inner
corners. The head moved back onto the uprights' rear face, so the centre and top monitor
edges overlap the inner corners of the shared 4080 uprights at X -17.1..0 and 580..597.1.
The monitor model is vendored from `../lg-27gp83b` @ `e5a15c3` into `src/lg_27gp83b/`.

A **fourth LG 27GP83B-B** (`top_monitor_shells`, `top_monitor_screens`,
`top_monitor_accents`, viewer-only, no mount modeled yet) is flipped **upside down** in
its own plane (thick 20.35 mm chin/bezel at the top, thin 8.24 mm bezel at the bottom) and
anchored with its **bottom edge on the centre monitor's top front edge** at
**(290, 763.5, 1103.93) mm**. Its screen-plane centre is (290, 678.87, 1265.51) mm and it
is pitched **27.6 deg down** so its screen-centre normal still passes through the lower
array's convergence point at **(290, 22.10, 921.53) mm**. Its body spans X -17.1..597.1,
Y 594.25..806.56, Z 1103.93..1446.48.

A viewer-only **V3I three-pedal unit** (CC BY-NC-SA 4.0) sits above the floor pedal deck as
the 14-layer `models/ffb-pedal-v3i.glb` (`v3i_pedals` layer, rides with the rig). It faces
the driver: model +X (overhead frame/servos) maps to rig +Y, model +Y to rig +Z, model +Z
to rig +X (proper rotation, left/right preserved), so the foot-pad face normals point
rig -Y and up. Centred on X 290; the hanging pedal layers (pads/arms) span Y
1111.2..1268.8, centred over the shifted deck at Y 1190; pad bottoms are 100 mm above the
deck top at Z 270. The overhead frame/servos run forward to Y 1848.4, clearing the front
uprights (top Z 360) with frame bottom Z 382.5 (22.5 mm gap). Overall bbox X
114.6..465.4, Y 1111.2..1848.4, Z 270..500.4. From the sibling
`DIY-Sim-Racing-FFB-Pedal-V3I` commit `4f250a1d`; not in the rig CAD BOM/STEP.

A black **RSL Speedwoofer 10S MKII** (381 x 441 x 394 mm, grille off) sits on the room floor
front-right (Y 866.26..1420, min X 855, 15 mm clear of the platform right edge X 840),
feet on the floor plane Z = **-300** (body Z -300..93.7). With the RS platform shifted
back to Y -145..1245 its front edge is now 175 mm ahead of the platform front. Its driver is aimed 45 deg diagonally back toward the seat; the rear
port/amp faces outboard/forward. It is viewer-only geometry vendored from
`../rsl-speedwoofer-10s-mkii` @ `ca50469` into `src/rsl_10s_mkii/`.

The full viewer scene is **2396.8 x 1993.4 x 1746.5 mm** (X -988.1..1408.74, Y 0..1848.44,
Z -300..1446.48) with **71 mesh nodes** (57 in the main GLB + 14 in the V3I pedal GLB).
Presets: **Rebuild concept - rig + seats + V3I pedals + sidecar + motion**, **Sidecar + rig
+ motion platform**, **Cable-run plexi only**, **Monitor head + lower monitors**, **V3I
pedals on floor pedal deck**, **Existing Pro Rig + seat area + RS motion**, **Base only**,
**Rebuild on RS ULTIMATE Gen 2**, **Monitors on stand (45 deg) + top monitor**, **Subwoofer
+ motion platform**, and motion jumps **Pose: full lean back (8.4 deg)**, **Pose: heave up
(+75 mm)**, **Pose: yaw right (10 deg)**, **Front actuator Y 1100 mm (stock D-beam max)**,
**Front actuator Y 1060 mm (stock min)** and **Front actuator at front upright (Y 1410)**.

Regenerate the viewer after geometry changes:

```powershell
uv run python tools/generate_viewer_models.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

## Modifications (status)

The rig is now **78 solids / 21 unique parts**, envelope **1741.46 x 1450 x 1210 mm**
(X -580.73..1160.73, Y 0..1450, Z 0..1210), total volume **28,809,271.93 mm cubed**
(viewer with the lower three-monitor array reaches Z 1103.93 mm, the flipped fourth top
monitor reaches Z 1446.48 mm, the RS platform / sidecar / subwoofer reach down to Z -300
mm; the full viewer scene envelope is **2396.8 x 1993.4 x 1746.5 mm**, X -988.1..1408.74,
Y 0..1848.44). The overhead second pedal deck is removed (M-021); the floor pedal deck slid
80 mm rearward to Y 1010..1370 and the front uprights came back 80 mm to the chassis front
at Y 1370..1450, shortened from 760 to 360 mm so they match the rear uprights 4080 x 360
(M-022). Inner plexi runs shortened to Y 80..1010 (5 x 160 + 130 per side, 22 panels
total). The wheel mount is tilted up 10 deg (M-023). The monitor head moved back 120 mm
to the rear face of the shared uprights (beam Y 880..920) and all monitors dropped so the
lower monitors' bottom edge is at Z 739.13 = wheel-mount top; the top monitor follows the
centre monitor's new top front edge (M-023). The eRacing-Lab RS ULTIMATE Gen 2 platform is
propagated as 30 motion-grouped viewer nodes via vendored `src/rs_ultimate/` @ `2b93f1d`
(mounted at RS Z 300, floor Z -300; rig slid 175 mm forward to RS origin Y 550 so rear
vertical actuators sit at Y 40 on the rear uprights) and driven by the 6-DOF + front
actuator position sliders (M-019/M-025).
Seat hardware is viewer-only (`tk-racing-pro` @ `03fd3ae`, M-018); the Sim-Rig-Sidecar is
seven static viewer nodes (`sim-rig-sidecar` @ `1d6396b` + `fractal-torrent` @ `39f40fe`,
M-020), pulled back 80 mm with the rig front and shifted 34.5 mm further left for the
shifted-mount swept clearance (M-025); the V3I triple pedal unit is a viewer-only
14-layer GLB (M-024). Rig CAD model/BOM/STEP contain 78 solids / 21 unique parts;
viewer-only additions do not change them.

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
| `extrusion-4040-580` | 2 | 40 x 40 x 580 | 386,299.18 | 2 floor pedal-deck crossbars |
| `extrusion-4080-360` | 4 | 40 x 80 x 360 | 454,415.36 | 2 front uprights (Y 1370..1450) + 2 rear corner uprights (Y 0..80), all Z 0..360 |
| `plate-side` | 2 | 360 x 160 x 10 | 217,661.19 | 2 floor pedal-deck side plates |
| `plate-top` | 1 | 600 x 360 x 10 | 1,924,564.60 | Floor pedal-deck top plate |
| `plate-wheel-mount` | 1 | 580 x 160 x 4 | 262,434.04 | Existing Pro Rig wheel mount plate, tilted up 10 deg |
| `bracket-wheel-mount` | 2 | 12 x 116 x 105 | 146,160.00 | Approximate wheel-mount brackets to the shared uprights |
| `extrusion-4080-1210` | 2 | 40 x 80 x 1210 | 1,527,340.52 | Shared wheel + monitor uprights (X -40..0 / 580..620, Y 800..880, Z 0..1210) |
| `extrusion-4080-1250` | 1 | 40 x 80 x 1250 | 1,577,831.11 | Monitor middle beam on shared uprights' rear face (Y 880..920, Z 881.53..961.53) |
| `extrusion-4080-580` | 2 | 40 x 80 x 580 | 732,113.64 | Monitor side arms, pivoting at X = 290 +/- 513.64, Y 750, 45 deg outboard |
| `plate-vesa-220` | 3 | 220 x 220 x 4 | 174,449.21 | Donor VESA 100/200 monitor plates (centre + 2 side) |
| `plate-monitor-clamp-left` | 1 | 175.3 x 120.8 x 6 | 75,957.28 | Upstream v0.4.5 tapered clamp plate, top-left of beam (Z 961.53..967.53) |
| `plate-monitor-clamp-right` | 1 | 175.3 x 120.8 x 6 | 75,957.28 | Upstream v0.4.5 tapered clamp plate, bottom-right of beam (Z 869.53..875.53) |
| `bracket-monitor-clamp-h` | 8 | 26 x 24 x 4 | 2,496.00 | Corner bracket horizontal legs |
| `bracket-monitor-clamp-v` | 8 | 26 x 4 x 24 | 2,496.00 | Corner bracket vertical legs |
| `bolt-monitor-clamp` | 8 | O9 x 8 | 508.94 | Clamp bolt heads/studs |
| `bolt-monitor-pivot` | 2 | O12 x 96 | 10,857.34 | Arm pivot bolts (Z 831.53..927.53) |
| `plexi-panel-200x160x3` | 18 | 3 x 160 x 200 | 95,601.80 | 3 mm plexiglass beam-gap panels: 4 outer + 5 inner per side, four O6.5 holes each |
| `plexi-panel-200x80x3` | 2 | 3 x 80 x 200 | 47,601.80 | Outer beam-gap filler panels against the shared uprights, four O6.5 holes each |
| `plexi-panel-200x130x3` | 2 | 3 x 130 x 200 | 77,601.80 | Inner beam-gap filler panels against the shifted floor pedal deck, four O6.5 holes each |

- **Base frame (unchanged baseline)** - two 1450 mm `40120` side rails (X 0..40 and
  540..580) tied by three 500 mm `40120` crossmembers at Y = 0..40, 450..490 and
  1410..1450. Everything below Z = 120 stays as captured.
- **Floor pedal deck (shifted 80 mm rearward, M-022)** - the two 10 mm `plate-side` plates
  at X = -10..0 and 580..590 now span Y = 1010..1370, Z = 0..160; the 10 mm `plate-top`
  (600 x 360 mm) spans Y = 1010..1370, Z = 160..170; the two true 40 x 40 `4040` crossbars
  sit at Y = 1030 and 1350, Z = 120..160. Geometry is otherwise unchanged.
- **Shared wheel + monitor uprights (replaces both old pairs)** - two `4080` x 1210
  uprights at X = -40..0 and 580..620, Y = 800..880, Z = 0..1210 carry both the tilted wheel
  mount plate (X 0..580, Y 657.14..748.08, Z 579.55..739.13) + brackets on their front face
  and the monitor head on their rear face. The shifter side arm is removed (M-002).
- **Upper 40120 frame (new)** - two `40120` x 1450 upper side beams directly above the
  base rails at X = 0..40 and 540..580, Y = 0..1450, Z = 240..360 (top at 360), joined at
  the front (pedal-deck) end by one `40120` x 500 crossmember at Y = 1410..1450,
  Z = 240..360.
- **Front uprights (shortened, moved back, M-022)** - two `4080` x 360 uprights at
  X = -40..0 and 580..620, Y = 1370..1450, Z = 0..360, back at the chassis front and the
  same height as the rear uprights. They sit immediately in front of the shifted floor pedal
  deck (deck front edge Y = 1370).
- **Overhead second pedal deck** - removed (M-021). Only the floor pedal deck remains.
- **Wheel mount (tilted up 10 deg, M-023)** - existing Pro Rig trapezoid plate (580 x 160 x
  4, O110 bore) + two approximate brackets, rotated about X through the plate centre
  (290, 678, 660) so the driver-facing normal points 10 deg upward, then shifted 1 mm toward
  the driver. Plate bbox X 0..580, Y 657.14..748.08, Z 579.55..739.13; brackets X -6..6 /
  574..586, Y 667.19..799.66, Z 549.69..673.24 (0.34 mm clear of the uprights); wheel-mount
  top Z = **739.13**.
- **Monitor head (v0.4.5, rear-mounted on the shared uprights, M-023)** - `4080` x 1250
  middle beam at X -335..915, Y **880..920**, Z **881.53..961.53** (rear face of the shared
  uprights); centre 220 mm VESA plate 2 in ahead (Y 825.2..829.2, Z 811.53..1031.53);
  tapered 6 mm clamp plates (left top Z 961.53..967.53, right bottom Z 869.53..875.53) with
  8 corner brackets + 8 clamp bolts; two 580 mm side arms pivoting at X = 290 +/- 513.64,
  Y 750, swung **45 deg**, with O12 x 96 pivot bolts; outer 220 mm VESA plates at
  (-279.30, 591.39) / (859.30, 591.39), Z 811.53..1031.53. The side plates slide
  t = 151.51 mm from the pivot along the arms; side clamp plates/brackets move inward
  216.36 mm.
- **Monitors (viewer-only)** - three LG 27GP83B-B panel heads (614.2 x 364.8 x 51.7 mm,
  VESA 100x100) vendored from `../lg-27gp83b` @ `e5a15c3` into `src/lg_27gp83b/`.
  Centre monitor Y **763.5..815.2** (screen front 763.5, back 815.2); side monitors at
  45 deg with their front inner corners touching the centre monitor at (-17.1, 763.5) /
  (597.1, 763.5), bodies max Y 800.06. Every lower monitor's physical bottom edge is at
  **Z 739.13 = wheel-mount top** (centre plane Z 921.53). Each VESA plate is held 2 in
  (50.8 mm) off its extrusion (mount stack left as empty space) and each monitor back sits
  10 mm off the plate face on cable spacers. With the head moved back behind the uprights,
  the centre and top monitor edges overlap the inner corners of the shared 4080 uprights
  at X -17.1..0 and 580..597.1.
- **Fourth monitor (viewer-only, placement only, M-017/M-023)** - flipped **upside down
  in its own plane** (thick 20.35 mm chin/bezel on top, thin 8.24 mm bezel below), stacked
  with its **bottom edge on the centre monitor's top front edge** at
  **(290, 763.5, 1103.93) mm** (`top_monitor_gap_mm = 0`). Screen-plane centre
  (290, 678.87, 1265.51) mm; pitched 27.64 deg down through the convergence point
  (290, 22.10, 921.53) mm. Body X -17.1..597.1, Y 594.25..806.56, Z 1103.93..1446.48.
  No bracket, arm or VESA mount is modeled yet. Viewer nodes `top_monitor_shells` /
  `top_monitor_screens` / `top_monitor_accents`, toggled together by `show_top_monitor`.
- **Plexiglass cable-run enclosure (new)** - 22 sheets of 3 mm clear plexiglass for the
  40 mm beam-gap cavity:
  - Beam-gap panels are 200 mm tall (Z 80..280) and overlap the lower rail and upper beam
    by 40 mm. Per side the **outer** face runs from the rear upright face (Y 80) to the
    shared upright (Y 800): 4 x 160 mm + 1 x 80 mm panels. The **inner** face runs from
    Y 80 to the shifted floor pedal-deck rear edge (Y 1010): 5 x 160 mm + 1 x 130 mm
    panels. X lanes: -3..0 outer-left, 40..43 inner-left, 537..540 inner-right,
    580..583 outer-right. Bolt holes sit 20 mm in from panel ends and at Z = 100 / 260.
    The 40 mm space between each outer/inner pair is an enclosed cable run.
- **Rear supports (done)** - two `4080` x 360 uprights in the rear outer corners,
  X -40..0 and 580..620, Y 0..80, Z 0..360 (top flush with the upper 40120 top; 80 mm
  deep in Y). Together with the shared pair and the front pair they carry the upper 40120
  beams at six points.
- **Seat area (viewer-only, ported from `tk-racing-pro` @ `03fd3ae`)** - two 4040 x 500
  seat rails at X 40..80 / 500..540, Y 0..500, Z 120..160 with 12 corner brackets
  (`seat_rails`, 14 solids, overall X 6..574, Y 0..519, Z 120..160); a forward-sticking
  12 mm U pull handle on two pivot blocks (crossbar at Y 544, Z 204; overall X 76..504,
  Y 412..550, Z 184..220); and two telescoping seat sliders with a V-shaped front release
  bar (`seat_sliders` = 10 slider solids + 17 handle solids; overall X 38..542,
  Y 65..476.5, Z 159.5..182 for the sliders, X 38..542, Y 65..550, Z 159.5..220 with the
  handle). Both nodes ride with the rig in the motion sliders.
- **RS ULTIMATE Gen 2 motion platform (viewer-only)** - vendored `../rs-ultimate` @
  `2b93f1d`; 53 mechanical solids (electronics omitted) split into 30 nodes. Sim-rig RS
  origin is **(290, 550, -300)** (upstream Y 725 minus 175 mm): the rig slid 175 mm
  forward, so the rear vertical actuators sit at **X -86 / 666, Y 40** (centre of rear
  uprights Y 0..80) and the front pair defaults to **Y 1060**. Rear pair is fixed in
  motion.js; the **Front actuator Y** slider moves only the front pair (with pucks, slick
  rings and rods) from **1060 to 1410 mm** (1410 = front upright centreline), and `spanX`
  changes front-pair left/right spacing 684..826 mm (default 752). Stock D beams support
  the front pucks only up to about Y 1100, so above that they overhang the D beam.
  Static RS parts are bottom frame, corner brackets, sliding plates and lower mounts; the
  rest move via `tools/motion.js` (heave +/-75, pitch +/-8.4 down to +/-4.95 at frontY
  1410, roll +/-11.4 at default span, surge/sway +/-50, yaw +/-10). Rig, seat, V3I pedal
  and monitor nodes use the "rig" group; sidecar and subwoofer stay static.
- **RS platform floor note** - with origin Y 550 the RS bottom platform spans rig Y
  -145..1245 (front no longer flush with the subwoofer at Y 866..1420); floor Z -300.
- **V3I three-pedal unit (viewer-only)** - `models/ffb-pedal-v3i.glb` (14 nodes, 214,125
  triangles, coarse 5 mm / 1.2 rad tessellation), from the sibling
  `DIY-Sim-Racing-FFB-Pedal-V3I` commit `4f250a1d` (CC BY-NC-SA 4.0). Root matrix maps
  model X -> rig +Y (overhead frame/servos forward), model Y -> rig +Z, model Z ->
  rig +X (proper rotation, left/right preserved); foot-pad faces point rig -Y (toward
  the driver) and up. World bbox X 114.60..465.40, Y 1111.20..1848.44, Z 270.00..500.43:
  centred X 290, hanging pedal layers Y 1111.2..1268.8 centred over the deck at Y 1190,
  pad bottoms 100 mm above deck top Z 170 (Z 270). The overhead frame/servos overhang
  forward to Y 1848.4, clearing the front uprights (top Z 360) by 22.5 mm (frame bottom
  Z 382.5). Rides with the rig; no mounting modeled; not in rig CAD/BOM/STEP.
- **Sim-Rig-Sidecar (viewer-only, static)** - vendored `../sim-rig-sidecar` @ `1d6396b`
  and `../fractal-torrent` @ `39f40fe`; 7 nodes. World origin (-985.1, 68.24, -300), pulled
  back 80 mm with the rig front (frame Y 68.24..1450, rack/plexi Y 65.065..1453.0); overall
  bbox X -988.1..-372.5, Y 65.065..1453.0, Z -300..385.8. Right face X -372.5 leaves
  10 mm to the recalculated swept left reach X -362.5 (sweep -362.41) at the default
  mounts (front actuator Y 1060, spanX 752). Moving frontY forward or widening spanX
  increases the swept reach toward the sidecar.
- **Subwoofer (viewer-only)** - RSL Speedwoofer 10S MKII (381 x 441 x 394 mm, grille off),
  front-right on the floor: X 855..1408.74, Y 866.26..1420, Z -300..93.7; front flush with
  the platform front Y 1420, 15 mm right of the platform edge X 840, driver aimed 45 deg
  back toward the seat.
- Fasteners, brackets and T-nuts are not modelled. Seat setup stays as on the real rig
  (not part of the baseline chassis model).

Eight of the ten baseline chassis bodies still match the Fusion capture 1:1 (worst
per-body volume deviation 2.1e-7 relative, worst bounding-box deviation 0.0001 mm);
the floor pedal deck (its 2 side plates, top plate and 2 crossbars) is intentionally
shifted 80 mm rearward. The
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

rig = build_assembly()             # 78-solid Compound in the assembly frame
bodies = build_instances()         # placed bodies with names and part keys
member = profile_4080(750)         # any length, local frame
```

Assembly frame: +X across the rig, +Y from the seat end toward the pedal deck (Y = 1450),
+Z up, origin at the seat-end left-bottom corner of the base frame.

## Exports

| File | What it is |
|---|---|
| `exports/sim-rig.step` | Complete 78-solid rig assembly |
| `exports/parts/<part-key>.step` | One STEP per unique part (21 files) |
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
| `src/sim_rig/model.py` | Placement of all 78 bodies + BOM |
| `src/rs_ultimate/` | Vendored first-party RS ULTIMATE Gen 2 reference CAD package (`../rs-ultimate` @ `2b93f1d`) used by the viewer generator for the 30 motion-grouped platform nodes |
| `src/lg_27gp83b/` | Vendored first-party LG UltraGear 27GP83B-B panel-head reference CAD package (`../lg-27gp83b` @ `e5a15c3`) used by the viewer generator for the three-monitor array and fourth top monitor |
| `src/rsl_10s_mkii/` | Vendored first-party RSL Speedwoofer 10S MKII reference CAD package (`../rsl-speedwoofer-10s-mkii` @ `ca50469`) used for the front-right floor subwoofer |
| `src/sim_rig/_sidecar/` | Vendored first-party Sim-Rig-Sidecar package (`../sim-rig-sidecar` @ `1d6396b`) used for the 7 static sidecar nodes |
| `src/fractal_torrent/` | Vendored first-party Fractal Design Torrent package (`../fractal-torrent` @ `39f40fe`) used by the sidecar's footless Torrent TG |
| `src/sim_rig/seat.py` | Seat rails, corner brackets, forward U pull handle and seat sliders ported from `tk-racing-pro` @ `03fd3ae` |
| `src/sim_rig/sidecar.py` | World placement of the sidecar on the Z -300 floor, pulled back 80 mm with the rig front |
| `src/sim_rig/pedals.py` | V3I three-pedal placement constants and root-matrix transform |
| `tools/motion.js` | 6-DOF + front-actuator position motion driver adapted from `rs-ultimate` @ `2b93f1d` to the shifted sim-rig mount |
| `src/sim_rig/export.py` | Regenerates `exports/` (STEP, metrics, BOM) |
| `tools/generate_viewer_models.py` | Builds `models/sim-rig.glb` from build123d for the viewer |
| `viewer.json` | Shared hardware-viewer manifest (44 controls, 56 layers, 15 presets, 8 motion sliders, explode) |
| `models/sim-rig.glb` | Main GLB asset for the viewer (57 nodes) |
| `models/ffb-pedal-v3i.glb` | Viewer-only V3I three-pedal GLB (14 layers, baked rig-frame root matrix) |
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
