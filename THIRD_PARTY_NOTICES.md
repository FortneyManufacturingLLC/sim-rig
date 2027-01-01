<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Third-Party Notices

First-party material is licensed as described in `NOTICE`. Third-party tools and
dependencies are **not** relicensed by the first-party licenses and are not bundled here:

| Component | Use in this repo | Third-party terms |
|---|---|---|
| [build123d](https://github.com/gumyr/build123d) | CAD modelling (via `fortney-cad`) | Apache-2.0 |
| OpenCascade (OCP / OCCT) | Geometry kernel (via `build123d`) | LGPL-2.1 with OCCT exception |
| [uv](https://docs.astral.sh/uv/) | Python environment and lockfile | Apache-2.0 / MIT |
| pytest | Tests | MIT |

First-party vendored code (not third-party):

- `src/rs_ultimate/` is a synced copy of the first-party Fortney **RS ULTIMATE Gen 2**
  reference CAD package from the sibling `rs-ultimate` repository, vendored at commit
  `2b93f1d` (geometry CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only; no third-party
  code added beyond the shared dependencies listed above). `tools/motion.js` is adapted
  from the same repository at the same commit for the sim-rig frame. Used only by
  `tools/generate_viewer_models.py` / the viewer to show and move the RS ULTIMATE mounted
  under the rig.

- `src/sim_rig_sidecar/` is a synced copy of the first-party Fortney **Sim-Rig-Sidecar**
  package from the sibling `sim-rig-sidecar` repository, vendored at commit `1d6396b`
  (CERN-OHL-S-2.0; no third-party code added beyond the shared dependencies). `src/fractal_torrent/`
  is a synced copy of the first-party **Fractal Design Torrent** open reference CAD package
  from the sibling `fractal-torrent` repository at commit `39f40fe` (CERN-OHL-S-2.0;
  unofficial, not affiliated with Fractal Design), used for the sidecar's footless Torrent TG.
  `src/sim_rig/seat.py` ports the seat rails, pull handle and seat sliders from the first-party
  `tk-racing-pro` repository at commit `03fd3ae` (CERN-OHL-S-2.0).

- `models/ffb-pedal-v3i.glb` is a world-positioned copy of the exported model from the sibling
  `DIY-Sim-Racing-FFB-Pedal-V3I` repository (working tree after commit `d938080c`, which is a
  FortneyMFG fork of the DIY Sim Racing FFB Pedal V3 design by ChrGri and contributors). It is
  licensed **CC BY-NC-SA 4.0 (Creative Commons Attribution-NonCommercial-ShareAlike 4.0
  International)**, not CERN-OHL-S; the `ffb_pedal` source package and upstream V3 STEP are
  not vendored here. The GLB contains the 14 viewer layers of the three-pedal unit (frame,
  rails/servos, screws, pedals, linkages, carriages), re-tessellated at 5 mm linear / 1.2 rad
  angular tolerance, with a rig-frame root matrix added. It is used only as viewer-only
  geometry (not in the rig CAD assembly, BOM or STEP exports) and is not affiliated with or
  endorsed by ChrGri or the DIY-Sim-Racing-FFB-Pedal contributors.

- `src/lg_27gp83b/` is a synced copy of the first-party Fortney **LG UltraGear
  27GP83B-B** open reference CAD package (panel head in VESA configuration) from the
  sibling `lg-27gp83b` repository, vendored at commit `e5a15c3` (geometry
  CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only; unofficial, not affiliated with LG).
  It is used only by `tools/generate_viewer_models.py` to show the three-monitor array and
  the flipped fourth monitor above the centre screen.

- `src/rsl_10s_mkii/` is a synced copy of the first-party Fortney **RSL Speedwoofer 10S
  MKII** open reference CAD package from the sibling `rsl-speedwoofer-10s-mkii` repository,
  vendored at commit `ca50469` (geometry CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only;
  unofficial, not affiliated with RSL Speakers). It is used only by
  `tools/generate_viewer_models.py` / `sim_rig.subwoofer` to show the subwoofer on the floor
  beside the motion platform.

Add a row here with source and license before adding any third-party CAD, images or code.
