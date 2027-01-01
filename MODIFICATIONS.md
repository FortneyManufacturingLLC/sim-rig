<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Modifications

Baseline: [`FortneyManufacturingLLC/tk-racing-pro`](https://github.com/FortneyManufacturingLLC/tk-racing-pro)
v0.4.0 (reference commit `63032bf`), which reconstructs the Fusion 360 capture
`reference/fusion-v1.0/Sim Rig.step` with the 4040 scale correction applied and the
two transducer mounting plates removed. `sim-rig` is a product fork of that reference;
the `upstream` git remote points at the reference checkout so updates can be fetched.

All dimensions are millimetres in the assembly frame: +X across the rig, +Y from the seat
end toward the pedal deck (Y = 1450), +Z up, origin at the seat-end left-bottom corner of
the base frame.

## Status

Shared-upright + front-mounted monitor concept: the separate 4080 x 760 wheel uprights
and 4080 x 1210 monitor uprights are replaced by one shared pair of 4080 x 1210 uprights
at Y 800..880 used for both the wheel mount and monitor head; the monitor head moves to
their front face above the wheel mount, bringing the monitors in line with the wheel plate
(centre monitor Y 643.5..695.2 vs wheel plate Y 670..750). Side arms/plates repositioned
at 45 deg with side monitors touching the centre monitor; 2 in undrawn mount gap and 10 mm
cable spacers; four vertical plexi sheets removed with the merged uprights. Floor
pedal-deck position adjustment still TBD. Model: 85 solids, 22 unique parts, envelope
1741.46 x 1530 x 1210 mm, volume 33,047,170.98 mm3; viewer adds four LG 27GP83B-B
monitors (three-monitor array plus a fourth flipped upside down in its own plane so the
thick chin/bezel is on top, bottom edge anchored to the centre monitor's top front edge
at (290, 643.5, 1242.4) with the screen-plane centre moved back to (290, 558.87, 1403.98)
and pitched 27.64 deg down at the lower array's convergence point, mount not modeled),
the front-right RSL Speedwoofer 10S MKII, the ported `tk-racing-pro` seat area (4040
seat rails + brackets, forward U pull handle, seat sliders + V release bar), the 30
motion-grouped RS ULTIMATE Gen 2 nodes with 6-DOF + spacing sliders, and the static
Sim-Rig-Sidecar (24 in 1530 frame, rack plate, rails, plexi, footless Torrent TG). The
current RS mount puts the rig base underside at RS Z 300 and the room floor at rig
Z -300 (sidecar and subwoofer moved to that floor). The sidecar is shifted 2.5 mm left
of its package placement to keep the design 10 mm clearance to the recomputed swept
reach X -327.9 at default 752 x 1020 mm actuator spacing. Full viewer scene envelope:
**2362.3 x 1533 x 1885.0 mm** (X -953.6..1408.74, Y 0..1533, Z -300..1584.95 mm). Rig
CAD remains 85 solids / 22 unique parts; seat, sidecar and RS are viewer-only.

## Change register

Add one row per Fortney change; keep the code, tests, viewer and exports in sync.

| ID | Date | Area / part | Change | Reason | Files touched | Status |
|---|---|---|---|---|---|---|
| - | 2026-12-31 | `extrusion-4040-580` | Baseline synced from `tk-racing-pro`: true 40 x 40 mm 4040 section replaces the capture's 96.731 % scaled section; crossbars fill Z = 120..160 | Fix McMaster-Carr import scale error | `profile_sections.py`, `params.py`, tests, exports | baseline |
| - | 2026-12-31 | chassis | Removed the two transducer mounting plates (`plate-mount`, reference bodies 0 & 6); chassis is 10 bodies / 11,309,381.96 mm3 | Transducer mounts were experiments, not part of the rig | `model.py`, `plates.py`, `params.py`, tests, exports | baseline |
| M-001 | 2026-12-31 | existing wheel uprights | Keep the two Pro Rig 4080 x 760 uprights about where they are: X -40..0 and 580..620, Y 800..880, Z 0..760 | Existing superstructure stays for now | `params.py`, `model.py`, tests, viewer, exports | done |
| M-002 | 2026-12-31 | shifter mount | Do not carry over the 4080 side arm / 4040 support leg / top plate; no shifter-mount geometry in the product model or viewer | Shifter mount removed from the rig plan | `model.py`, `viewer.json`, tests | done |
| M-003 | 2026-12-31 | wheel mount | Carry over existing Pro Rig wheel mount plate (`plate-wheel-mount`, 580 x 160 x 4, approximate reference) + two approximate side brackets (`bracket-wheel-mount`), plate at X 0..580, Z 580..740, Y around 676..680 | Wheel mount stays with the existing uprights | `superstructure.py`, `params.py`, `model.py`, `export.py`, viewer, tests | done |
| M-004 | 2026-12-31 | upper 40120 frame | Add two donor 40120 x 1450 upper side beams directly above the base rails (X 0..40 and 540..580, Y 0..1450, Z 240..360, top at Z = 360) + one donor 40120 x 500 front crossmember (X 40..540, Y 1410..1450, Z 240..360). Donor middle/rear crossmembers omitted (would interfere with the seat) | Second layer supported by six vertical supports (see M-006); top height chosen at a round 360 mm, about old shifter-arm height | `params.py`, `model.py`, tests, viewer, exports | done |
| M-005 | 2026-12-31 | donor front uprights | Add donor 4080 x 760 uprights just in front of the chassis: X -40..0 and 580..620, Y 1450..1530, Z 0..760 | Donor chassis wheel uprights in the front corners, moved fully in front of the pedal deck so they do not interfere with it | `params.py`, `model.py`, tests, viewer, exports | done |
| M-008 | 2026-12-31 | second pedal deck | Re-use donor's pedal deck as a second overhead pedal deck: 2 side plates + top plate + 2 x 4040 x 580, flipped 180 degrees about Z, tilted 15 degrees about X with the seat-facing edge raised; lower arc centre of the lowest side-plate bolt slot (canonical U=40, V=80, the 30 mm vertical slot) aligned to the upper beams' top side-face T-slot centreline at Z = 340; deck lowered 32.5 mm from old Z=360 contact, spans Y ~1057..1444 and Z 327.5..509.8, crossbars clear beam top by ~9 mm | Mount pedals inverted under the deck; side-panel bolt slot now bolts into the top beam slot instead of floating above the beam | `params.py`, `model.py`, tests, viewer, exports | done |
| M-009 | 2026-12-31 | monitor stand | Add donor triple monitor stand (no feet): 2 x 4080 x 1210 uprights in same X lanes/orientation as wheel uprights, 80 mm behind their rear face (X -40..0 / 580..620, Y 960..1040, Z 0..1210) with the triple head mounted behind them (head geometry updated by M-012) | Mount the monitor triple setup on the rig using donor parts, with the head behind the uprights; uprights moved back 80 mm from the wheel uprights | `superstructure.py`, `params.py`, `model.py`, tests, viewer, exports | done |
| M-010 | 2026-12-31 | plexiglass cable-channel panels | Add four 3 mm clear plexiglass panels enclosing the vertical gap between the stacked 40120 beams on each side: outer + inner sheet per side (X -3..0, 40..43, 537..540, 580..583; Y 620..780; Z 80..280). Panel 200 mm tall (120 mm gap + 40 mm overlap each beam) x 160 mm long, four Ø6.5 mm holes at overlap centroids (Y 640/760; Z 100 lower rail first slot / Z 260 upper beam first slot) | Hide cables in the 40 mm wide channel between outer and inner sheets, bolted into the first side-face T-slot of each beam | `plates.py`, `params.py`, `model.py`, tests, viewer, exports | done |
| M-011 | 2026-12-31 | cable-run enclosure | Extend plexi into a tiled cable-run enclosure (28 sheets, 3 mm): outer beam-gap runs from rear upright to wheel upright (Y 80..800: 4 x 160 + 1 x 80 per side), inner beam-gap runs from rear upright to floor pedal-deck front edge (Y 80..1090: 6 x 160 + 1 x 50 per side), all Z 80..280 with holes at first side-face slots Z 100 / 260; vertical between-upright sheets between wheel (Y 800..880) and monitor (Y 960..1040) uprights at Y 840..1000 (overlap 40 each): outer sheets X -43..-40 / 620..623, Z 0..760 (5 x 2 holes); inner sheets X 0..3 / 577..580, Z 360..760 (3 x 2 holes) | Enclose the 40 mm cable runs along the beams and up between the wheel and monitor uprights; provide inside/outside surfaces for electronics mounting | `plates.py`, `params.py`, `model.py`, tests, viewer, exports | done |
| M-006 | 2026-12-31 | rear corner supports | Model two 4080 x 360 rear corner uprights in the same outside X lanes and orientation as the wheel uprights: X -40..0 / 580..620, Y 0..80, Z 0..360 (top flush with the upper 40120 top); completes six supports under the upper 40120 beams | Provide the planned rear supports at upper-beam height for now | `params.py`, `model.py`, tests, viewer, exports | done |
| M-012 | 2026-12-31 | monitor head sync | Pull `tk-racing-pro` upstream monitor stand updates through v0.4.5 (commit `64a6e5a`) into the rig-mounted head: 4080 x 1250 middle beam (X -335..915, Y 1040..1080, Z 1020..1100), tapered plan-traced clamp plates (`plate-monitor-clamp-left` top Z 1100..1106, `-right` bottom Z 1008..1014), 8 corner brackets (h+v legs) + 8 clamp bolts, centre VESA plate on driver face, side arms pivoting at the clamp plate corners (X = 290 +/- 730, Y 910) 20 deg outboard of straight back with O12 x 96 pivot bolts, outer VESA plates parallel to arms; 1829 mm across swung arms | Upstream monitor mount is substantially more accurate (plan-traced); pull all reference updates on demand | `superstructure.py`, `params.py`, `model.py`, tests, viewer, exports | done |
| M-013 | 2026-12-31 | RS ULTIMATE viewer integration | Propagate `tk-racing-pro` commit `c5e6fcd` RS ULTIMATE Gen 2 integration: vendor first-party `src/rs_ultimate/` @ `be5ce5f`, add viewer-only nodes `rs_bottom_assembly` (dark, 42 solids, X -260..840, Y 30..1420, Z -220..-6) and `rs_vertical_actuators` (dark red, 4 solids, XY (-86, 215), (666, 215), (-86, 1235), (666, 1235), Z -20..560) at offset (290, 725, -220); add controls/layers/"Rebuild on RS ULTIMATE Gen 2" preset; viewer nodes only (not in 91-solid CAD assembly/BOM/STEP exports) | Bring the sim-rig viewer in line with the updated `tk-racing-pro` viewer and its RS ULTIMATE under-rig model | `src/rs_ultimate/`, `pyproject.toml`, `THIRD_PARTY_NOTICES.md`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_viewer.py`, `models/sim-rig.glb`, `docs/index.html`, `exports/sim-rig-viewer.html`, `README.md` | done |
| M-014 | 2026-12-31 | three-monitor array | Vendor LG 27GP83B-B panel-head model (`src/lg_27gp83b/` @ `e5a15c3`) and mount three monitors in the viewer. Centre monitor plate 2 in (50.8 mm) ahead of beam driver face (Y 987.2), monitor back 12 mm ahead of plate centre (10 mm spacer to plate face; cables clear). Side monitors yawed 45 deg; side arms pivoted at shifted clamp corners X -223.64 / 803.64, Y 910; clamp plates + brackets moved inward 216.36 mm; side VESA plate centres solved at (-279.30, 751.39) / (859.30, 751.39), Y 751.39, arm slide t=151.51 from pivot (plate 246.51 from arm inboard end). Side monitor front inner corners meet centre monitor front corners at (-17.1, 923.5) / (597.1, 923.5). CAD envelope now X -580.73..1160.73; monitors are viewer-only nodes `monitor_shells`, `monitor_screens`, `monitor_accents` | Mount the user's three LG 27GP83B-B monitors on the stand with 2 in mount stack space, 10 mm cable spacers and 45 deg touching side monitors | `src/lg_27gp83b/`, `params.py`, `model.py`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_monitors.py`, `tests/test_superstructure.py`, `tests/test_viewer.py`, `models/sim-rig.glb`, `docs/index.html`, `exports/sim-rig-viewer.html`, `README.md` | done |
| M-015 | 2026-12-31 | shared wheel/monitor uprights | Replace separate wheel uprights (4080 x 760, Y 800..880) and monitor uprights (4080 x 1210, Y 960..1040) with one shared pair of 4080 x 1210 uprights at X -40..0 / 580..620, Y 800..880, Z 0..1210. Mount v0.4.5 monitor head on their front face above the wheel mount: 4080 x 1250 beam Y 760..800, Z 1020..1100; centre VESA plate Y 705.2..709.2; clamp plates Y 639.17..760; pivots X -223.64 / 803.64, Y 630; arms at 45 deg; side VESA centres (-279.30, 471.39) / (859.30, 471.39). Remove 4 vertical plexi sheets (24 beam panels remain) | Monitors were too far back; user wants them in line with wheel plate and one upright pair serving both wheel and monitor mounts | `params.py`, `model.py`, `tools/generate_viewer_models.py`, `viewer.json`, tests, viewer, exports | done |
| M-016 | 2026-12-31 | subwoofer placement (viewer) | Vendor RSL Speedwoofer 10S MKII (`src/rsl_10s_mkii/` @ ca50469, grille off) and add viewer-only node `subwoofer`: floor Z originally -220, moved to **Z -300** by M-019 (same as current RS platform underside), just right of platform right edge X 840 with 15 mm gap (min X 855), front-most extent flush with platform front Y 1420, footprint X 855..1408.74, Y 866.26..1420, Z -300..93.7; driver aimed 45 deg diagonally back toward seat (normal -X/-Y), port/amp outboard/forward | Move the subwoofer to the front-right floor spot next to the motion platform (left side reserved for the sidecar) | `src/rsl_10s_mkii/`, `src/sim_rig/subwoofer.py`, `params.py`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_subwoofer.py`, tests, viewer, README | done |
| M-017 | 2026-12-31 | fourth monitor above centre (viewer) | Add a fourth LG 27GP83B-B flipped 180 deg in its own plane (`top_monitor_upside_down`) so the thick 20.35 mm chin/bezel is at the top and the thin 8.24 mm bezel at the bottom. Anchor its bottom edge to the centre monitor's top front edge at (290, 643.5, 1242.4) (`top_monitor_gap_mm = 0`, same X, screen-plane Y and top-edge Z as the centre monitor); the tilted screen-plane centre moves back to (290, 558.87, 1403.98) and the panel pitches 27.64 deg down so its screen-centre normal still passes through the lower three-monitor array's convergence point (290, -97.9, 1060). Placed body bbox X -17.1..597.1, Y 474.25..686.56, Z 1242.4..1584.95; viewer nodes `top_monitor_shells` / `top_monitor_screens` / `top_monitor_accents`, toggled together by `show_top_monitor` (one layer, `nodes` list); scene envelope then 1989.5 x 1530 x 1805.0 mm (superseded by M-019/M-020). No mount/bracket/arm modeled yet; viewer-only, not in CAD BOM/STEP exports | Add the requested fourth monitor for fun, flipped upside down with the thick bezel on top; move it back so its bottom edge aligns with the centre monitor's top front edge in Y and Z, while aiming at the same convergence point as the bottom monitors (the driver's head ideal) | `src/sim_rig/params.py`, `src/sim_rig/model.py`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_monitors.py`, `tests/test_viewer.py`, `models/sim-rig.glb`, `docs/index.html`, `exports/sim-rig-viewer.html`, `README.md` | done |
| M-018 | 2026-12-31 | seat area (viewer) | Port `tk-racing-pro` @ `03fd3ae` seat hardware into `src/sim_rig/seat.py` and add viewer-only nodes `seat_rails` (2 x 4040 x 500 rails at X 40..80 / 500..540, Y 0..500, Z 120..160 + 12 corner brackets; 14 solids, bbox X 6..574, Y 0..519, Z 120..160) and `seat_sliders` (2 telescoping tracks + V-shaped front release bar + forward-sticking 12 mm U pull handle on two pivot blocks; 27 solids, bbox X 38..542, Y 65..550, Z 159.5..220). Both ride with the rig in the motion sliders; not in CAD BOM/STEP | Bring in the user's recent rig-base updates, starting with the proper seat rails, sliders, release bar and pull handle | `src/sim_rig/seat.py`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_seat.py`, `tests/test_viewer.py`, viewer, README, THIRD_PARTY_NOTICES.md | done |
| M-019 | 2026-12-31 | RS ULTIMATE motion sliders + floor (viewer) | Re-vendor `src/rs_ultimate/` @ `2b93f1d` (53 mechanical solids, electronics omitted), split into 30 motion-grouped nodes across 18 sidebar controls and add `tools/motion.js` adapted to the sim-rig frame (`RS_ORIGIN_MM = [290, 725, -300]`). Add 8 sliders (heave, pitch, roll, surge, sway, yaw, spanX, spanY), 5 motion presets; all rig/seat/monitor nodes use `motion: rig`, RS nodes use their per-part groups, sidecar/subwoofer stay static. Mounted offset moves to (290, 725, -300): rig base underside at RS Z 300, platform underside/room floor at rig Z -300; subwoofer moved to Z -300 (bbox Z -300..93.7) | Bring in the RS ULTIMATE 6-DOF motion and spacing sliders so the rig, seats and monitors can be moved around, with the sidecar in place to show clearance | `src/rs_ultimate/`, `tools/motion.js`, `tools/generate_viewer_models.py`, `viewer.json`, `src/sim_rig/params.py`, `tests/test_viewer.py`, `tests/test_subwoofer.py`, viewer, README, THIRD_PARTY_NOTICES.md | done |
| M-020 | 2026-12-31 | Sim-Rig-Sidecar integration (viewer) | Vendor `src/sim_rig_sidecar/` @ `1d6396b` and `src/fractal_torrent/` @ `39f40fe`; add 7 static viewer nodes (`sidecar_frame`, `rack_plate`, `shelf_rails`, `sidecar_plexi`, `slide_rails`, `torrent_body`, `torrent_glass`) on the room floor Z -300 via `src/sim_rig/sidecar.py`. Recompute the swept left reach for the current RS mount/floor: -327.82 at default 752 x 1020 mm spacing, rounded up to `SIDECAR_SWEPT_LEFT_X_MM = -328.0`; sidecar world origin (-950.6, 148.24, -300), overall bbox X -953.6..-338.0, Y 145.065..1533.0, Z -300..385.8, right face X -338.0 leaving 10 mm design clearance (2.5 mm left of the sidecar package's -335.5). Add `sidecar-motion` preset, per-node controls/materials and a note that widening spanX moves the left actuators outward toward the sidecar. Not in rig CAD BOM/STEP | Bring the sidecar into the sim-rig scene so its placement and swept motion clearance can be seen with the motion sliders | `src/sim_rig_sidecar/`, `src/fractal_torrent/`, `src/sim_rig/sidecar.py`, `pyproject.toml`, `tools/generate_viewer_models.py`, `viewer.json`, `tests/test_sidecar.py`, `tests/test_viewer.py`, viewer, README, THIRD_PARTY_NOTICES.md | done |
| M-007 | 2026-12-31 | floor pedal deck | Minor floor pedal-deck position change (everything else about the deck stays the same) | Fit adjustment; details TBD | pending design discussion | planned |

## Planned / candidate changes

- **M-007 floor pedal deck** - minor position change only; deck geometry and base below
  Z = 120 stay unchanged.
- **Monitor array** - the 2 in (50.8 mm) mount stack between each VESA plate and the
  aluminium extrusion is modelled as empty space (not drawn), as are the 10 mm cable
  spacers between each plate face and monitor back. Arms/clamp plates/VESA plates are
  repositioned for 45 deg side monitors touching the centre monitor at the front corners;
  actual hinge/lock hardware and cable routing are TBD. Monitors are viewer-only geometry
  (not part of the CAD BOM/STEP exports).
- **Seat hardware / sidecar CAD inclusion** - the ported tk-racing-pro seat rails,
  pull handle, sliders and release bar, plus the Sim-Rig-Sidecar and Torrent, are
  viewer-only in `sim-rig` (not part of the 85-solid CAD assembly, BOM or STEP exports).
  Seat hardware rides with the rig in the motion sliders; the sidecar and subwoofer stay
  static on floor Z -300. The sidecar's 10 mm clearance is sized at the default
  752 x 1020 mm actuator spacing; widening `spanX` moves the left vertical actuators up
  to 37 mm outward toward the sidecar, so extreme poses at wide spacing can close that
  gap.
- **Fourth top monitor mounting** - the fourth LG 27GP83B-B is flipped upside down in
  its own plane (thick chin/bezel on top), with its bottom edge anchored to the centre
  monitor's top front edge at (290, 643.5, 1242.4); the screen-plane centre sits back at
  (290, 558.87, 1403.98) and is pitched 27.64 deg down at the lower array convergence
  point (290, -97.9, 1060). Only the panel is modeled; its bracket, arm, VESA plate,
  pivot and cable routing are TBD. Placement is viewer-only and does not affect the
  85-solid CAD assembly/BOM/STEP exports yet.
- **Donor chassis availability** - the second TK Racing chassis planned as a parts donor
  may be sold before purchase. All modelled "donor" parts are standard items (40120 /
  4080 / 4040 extrusion, 3 mm plexiglass, 220 mm VESA plates, fasteners) that can be
  sourced separately; the inverted-pedal mounting hardware will likely be a custom
  design built around the second pedal deck / pedal set rather than a direct donor swap.
- **Cable-run enclosure** - plexi layout is modelled as full tiled runs (beam outer
  80..800, inner 80..1090; vertical outer floor..760, inner 360..760). Bolt holes are
  Ø6.5 clearance holes at the geometry notes above; no bolts/T-nuts/fasteners modelled yet.
  Electronics mounting holes/standoffs are not modelled yet; the inside and outside faces
  of the vertical sheets and the outer beam-panel faces are available for that.
- **Second-deck mounting** - the lower arc centre of the lowest side-plate bolt slot (the
  30 mm vertical slot at canonical U=40, V=80) now sits on the upper beams' topmost
  side-face T-slot centreline at Z = 340, so the deck overlaps each upper beam between
  Z 327.5 and 360 and can bolt into that slot. Actual tilt angle, fore/aft position,
  pivot/brackets and pedal hardware are still to be refined once the layout is agreed.
- **Monitor stand mounting** - the monitor uprights are aligned with the wheel uprights
  (X -40..0 / 580..620), floor-standing 1210 mm donor length, and sit at Y 960..1040
  (80 mm behind the wheel uprights' rear face at Y = 880). The head is the upstream
  v0.4.5 plan-traced geometry shifted behind the uprights with the beam driver face at
  Y = 1040, no feet. Brackets tying the monitor uprights to the rig and the head unit to
  the uprights are not detailed yet.
- **Plexiglass cable-run enclosure** - 28 identical-format 3 mm sheets: 20 x 200x160,
  2 x 200x80, 2 x 200x50 beam-gap panels plus 2 x 760x160 outer and 2 x 400x160 inner
  vertical sheets. Tiling uses 160 mm nominal panels plus clipped fillers against the
  wheel uprights (80 mm), floor pedal deck (50 mm), and no fillers are needed vertically.
  Bolt diameters Ø6.5; no bolts/T-nuts modelled.
