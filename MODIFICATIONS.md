<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# Modifications

Baseline: [`FortneyManufacturingLLC/tk-racing-pro`](https://github.com/FortneyManufacturingLLC/tk-racing-pro)
v0.1.1 (reference commit `cf07c40`), which reconstructs the Fusion 360 capture
`reference/fusion-v1.0/Sim Rig.step` with the 4040 scale correction applied.

All dimensions are millimetres in the assembly frame: +X across the rig, +Y from the pedal
end to the wheel-deck end, +Z up, origin at the front-left-bottom corner of the base frame.

## Status

No Fortney modifications applied yet. The model is the unmodified TK Racing Pro baseline
(v0.1.1, true 40 x 40 mm 4040 deck crossbars filling Z = 120..160).

## Change register

Add one row per Fortney change; keep the code, tests and exports in sync.

| ID | Date | Area / part | Change | Reason | Files touched | Status |
|---|---|---|---|---|---|---|
| - | 2026-12-31 | `extrusion-4040-580` | Baseline synced from `tk-racing-pro` v0.1.1: true 40 x 40 mm 4040 section replaces the capture's 96.731 % scaled section; crossbars fill Z = 120..160 | Fix McMaster-Carr import scale error | `profile_sections.py`, `params.py`, tests, exports | baseline |

## Planned / candidate changes

Record candidate modifications here before implementing them.

- (none recorded yet)
