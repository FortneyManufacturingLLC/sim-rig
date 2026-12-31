<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Fortney Sim Rig

<p align="center">
  <img src="docs/images/rig-iso.png" alt="Fortney Sim Rig: modified TK Racing Pro simulator cockpit built in build123d" width="920">
</p>

<p align="center">
  <a href="https://github.com/gumyr/build123d"><img alt="CAD: build123d" src="https://img.shields.io/badge/CAD-build123d-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <a href="https://github.com/FortneyManufacturingLLC/fortney-cad"><img alt="Toolkit: fortney-cad v0.1.4" src="https://img.shields.io/badge/toolkit-fortney--cad%20v0.1.4-19457D?style=flat-square&labelColor=BCC4CC"></a>
  <img alt="Bodies: 12 (7 extrusions, 5 plates)" src="https://img.shields.io/badge/bodies-12%20(7%20extrusions%20%2B%205%20plates)-19457D?style=flat-square&labelColor=BCC4CC">
  <a href="LICENSE"><img alt="License: CERN-OHL-S-2.0" src="https://img.shields.io/badge/license-CERN--OHL--S--2.0-2F855A?style=flat-square&labelColor=BCC4CC"></a>
</p>

Fortney Manufacturing's working product repository for our **modified TK Racing Pro**
racing simulator cockpit, written in Python with
[build123d](https://build123d.readthedocs.io/) on the shared
[`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad) toolkit.

The baseline is the open-source reference reconstruction in
[`tk-racing-pro`](https://github.com/FortneyManufacturingLLC/tk-racing-pro) v0.1.1
(reference git commit `cf07c40`), carried in this repository as the starting geometry.
Fortney's own modifications are layered on top and listed in
[`MODIFICATIONS.md`](MODIFICATIONS.md) and [Modifications](#modifications).

> **Unofficial, not affiliated with TK Racing.** This is an independent reconstruction
> and modification of a commercially available simulator cockpit. "TK Racing",
> "TK Racing Pro" and related marks belong to their respective owner and are used only to
> identify the baseline product. See [`TRADEMARKS.md`](TRADEMARKS.md).

## Modifications

**Status: baseline only - no Fortney modifications have been applied yet.** The geometry
in this repository currently matches the `tk-racing-pro` v0.1.1 reference: twelve aluminium
bodies, 11,537,513.50 mm³ total, seven 40-series T-slot extrusions and five plates in three
designs, no fasteners. The baseline includes the 4040 scale correction (true 40 x 40 mm deck
crossbars; the Fusion capture had them at 96.731 % scale).

Every future change (extra profile members, new or revised plates, repositioned deck or
mount plates, hardware, accessories) gets a row in [`MODIFICATIONS.md`](MODIFICATIONS.md)
and is reflected in `params.py` / `model.py` / new modules here. The untouched baseline
stays available in the reference repository.

## Baseline: what is in the rig

| Part key | Qty | Envelope (mm) | Volume each (mm³) | Where it goes |
|---|---:|---|---:|---|
| `extrusion-40120-1450` | 2 | 40 x 120 x 1450 | 2,694,659.11 | Left and right base-frame side rails |
| `extrusion-40120-500` | 3 | 40 x 120 x 500 | 929,192.80 | Front, middle and rear frame crossmembers |
| `extrusion-4040-580` | 2 | 40 x 40 x 580 | 386,299.18 | Crossbars under the wheel deck (Y = 1110, 1430), fill Z = 120..160 |
| `plate-mount` | 2 | 118.9 x 154.3 x 6.35 | 114,065.77 | One horizontal inside the deck, one vertical on the left rail |
| `plate-side` | 2 | 360 x 160 x 10 | 217,661.19 | Left and right wheel-deck side plates |
| `plate-top` | 1 | 600 x 360 x 10 | 1,924,564.60 | Wheel-deck top plate |

- **Base frame** - two 1450 mm `40120` side rails (X = 0..40 and 540..580) tied by three
  500 mm `40120` crossmembers at Y = 0..40, 450..490 and 1410..1450.
- **Wheel deck** - two 10 mm `plate-side` plates at X = -10..0 and 580..590, Y = 1090..1450,
  Z = 0..160; one 10 mm `plate-top` (600 x 360 mm) at Z = 160..170; two `4040` crossbars
  under it at Y = 1110 and 1430, Z = 120..160, filling the gap between frame top and top
  plate. Left and right side plates are the same part.
- **Mount plates** - one `plate-mount` horizontal inside the deck
  (X = 230.55..349.45, Y = 1195.7..1350, Z = 143.65..150) and one vertical on the inner
  face of the left rail (X = 40..46.35, Y = 53.67..172.57, Z = -34.3..120).
- No fasteners, brackets or T-nuts are modelled in the baseline.

Ten of the twelve baseline bodies match the Fusion capture 1:1 (worst per-body volume
deviation 2.1e-7 relative, worst bounding-box deviation 0.0001 mm). The two 4040 deck
crossbars intentionally use the corrected true 40 x 40 mm section instead of the capture's
96.731 % scaled 38.6926 mm section; see the reference repository's fidelity table.

## Reusable extrusion profiles

[`profiles.py`](src/sim_rig/profiles.py) provides three 40-series T-slot profiles with any
cut length:

```python
from sim_rig.profiles import profile_4040, profile_4080, profile_40120

leg   = profile_4040(580)     # 40 mm square section, 580 mm long
beam  = profile_4080(1000)    # 80 x 40 mm, 1000 mm long
rail  = profile_40120(1450)   # 120 x 40 mm, 1450 mm long
```

Each builder returns one build123d `Part` whose cross-section lies in XY with its lower
left corner at the origin and whose length runs along +Z from `0` to `length_mm`.
`extrude_profile(name, length_mm)` is the generic entry point; `section_face(name)` returns
the cached 2-D cross-section.

| Profile | Section (mm) | Slots | Section area (mm²) | Used in baseline |
|---|---|---:|---:|---|
| `4040` | 40 x 40 | 4 | 666.033071 | Yes - 2 deck crossbars |
| `4080` | 80 x 40 | 6 | 1,262.264889 | No - spare member for modifications |
| `40120` | 120 x 40 | 8 | 1,858.385596 | Yes - 2 rails + 3 crossmembers |

Vendor-section notes from the baseline capture:

- The base-frame rails are **40 x 120** (eight open T-slots), not 4080. The reference
  contains no 4080 body; the `4080` builder is provided for our modifications and is
  synthesised as the two-module member of the same 40120 family.
- The `4040` builder is the true **40 x 40 mm** member of the 40-series family (1 module;
  area 666.033071 mm²), matching the deck gap: the 580 mm crossbars run Z = 120..160, flush
  with the frame top and the top plate underside. The Fusion capture had imported the
  McMaster-Carr 4040 model at 96.731 % scale (38.6926 mm across, leaving a 0.654 mm gap);
  the baseline carries the scale correction. `4080` is the 2-module section (spare, for
  accessories and modifications).

## Plates

[`plates.py`](src/sim_rig/plates.py) builds each unique plate in local coordinates (outline
in XY from the origin, thickness along +Z):

- `build_mount_plate()` - 118.9 x 154.3 x 6.35 mm rounded plate (R15 corners), 6 x Ø6.35
  holes. 2 off.
- `build_side_plate()` - 10 mm wheel-deck side plate, 360 x 160 mm envelope: flat top band
  above Z = 120, rounded R12.5 lobe below it, 65° tangent exit to the shoulder, 60° rear
  diagonal tangent to the R20 heel, 6 top slots (30 mm overall), one 30 mm vertical slot,
  one 50 mm vertical slot and 4 x Ø10 holes. 2 off.
- `build_top_plate()` - 10 mm wheel-deck top plate, 600 x 360 mm with 12 slots (four rows
  of two 230 mm horizontal slots, two 130 mm vertical slots per side) and 4 x Ø8 corner
  holes. 1 off.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11+ (3.13 recommended).

```powershell
uv sync
uv run pytest -q
uv run python -m sim_rig.export
```

`exports/` is committed: the `CAD` workflow reruns the export and fails if the committed
STEP or JSON files are stale.

```python
from sim_rig import build_assembly, build_instances, profile_4080

rig = build_assembly()             # 12-solid Compound in the baseline reference frame
bodies = build_instances()         # placed bodies with names and part keys
member = profile_4080(750)         # any length, local frame
```

The assembly frame matches the baseline capture: +X across the rig, +Y from the pedal end
to the wheel-deck end, +Z up, origin at the front-left-bottom corner of the base frame.

## Exports

| File | What it is |
|---|---|
| `exports/sim-rig.step` | Complete rig assembly |
| `exports/parts/<part-key>.step` | One STEP per unique part |
| `exports/metrics.json` | Volume, area, bounding box and solid count for the assembly and each part |
| `exports/bom.json` | Bill of materials with quantities and materials |

## Repository layout

| Path | What it is |
|---|---|
| `MODIFICATIONS.md` | Register of Fortney changes against the `tk-racing-pro` baseline |
| `src/sim_rig/params.py` | Every dimension as data: profiles, plates, layout, BOM materials |
| `src/sim_rig/profiles.py` | Reusable 4040 / 4080 / 40120 extrusion builders |
| `src/sim_rig/profile_sections.py` | Measured 2-D cross-sections of the vendor profiles |
| `src/sim_rig/plates.py` | The three aluminium plate builders |
| `src/sim_rig/model.py` | Placement of all bodies + BOM |
| `src/sim_rig/export.py` | Regenerates `exports/` (STEP, metrics, BOM) |
| `tests/` | Profile, plate, assembly and 1:1 reference regression tests |
| `reference/fusion-v1.0/Sim Rig.step` | Untouched Fusion 360 capture of the baseline (verification fixture only) |
| `docs/images/` | Rendered views of the generated assembly |
| `exports/` | Generated deliverables |

## Customising

- Change a dimension: edit the matching dataclass in [`params.py`](src/sim_rig/params.py),
  add a row to [`MODIFICATIONS.md`](MODIFICATIONS.md), then run
  `uv run python -m sim_rig.export` and commit the regenerated `exports/`.
- Call a profile or plate builder directly, e.g. `profile_4080(750)` or
  `build_side_plate(SidePlateParams(thickness_mm=12.0))`.
- If a helper becomes useful to another product, promote it into `fortney-cad` per house
  style and pin the new tag here.

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- Original CAD reconstruction, Fortney modifications and outputs (`exports/`, geometry
  source `profile_sections.py`, `profiles.py`, `plates.py`, `model.py`, `params.py`,
  `reference/`): **CERN-OHL-S-2.0** (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`). The
  underlying TK Racing Pro design is not owned by Fortney Manufacturing LLC; see
  [`NOTICE`](NOTICE) and [`COMMERCIAL_LICENSING.md`](COMMERCIAL_LICENSING.md).
- Python software (`export.py`, tests, workflows): **GPL-3.0-only**
  (`LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, `MODIFICATIONS.md`, policy documents, rendered images):
  **CC-BY-SA-4.0** (`LICENSES/CC-BY-SA-4.0.txt`)

See [`NOTICE`](NOTICE), [`TRADEMARKS.md`](TRADEMARKS.md),
[`GOVERNANCE.md`](GOVERNANCE.md), [`CONTRIBUTING.md`](CONTRIBUTING.md),
[`SECURITY.md`](SECURITY.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
