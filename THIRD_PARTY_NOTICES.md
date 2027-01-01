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
  `be5ce5f` (geometry CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only; no third-party
  code added beyond the shared dependencies listed above). It is used only by
  `tools/generate_viewer_models.py` to show the RS ULTIMATE mounted under the rig.

- `src/lg_27gp83b/` is a synced copy of the first-party Fortney **LG UltraGear
  27GP83B-B** open reference CAD package (panel head in VESA configuration) from the
  sibling `lg-27gp83b` repository, vendored at commit `e5a15c3` (geometry
  CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only; unofficial, not affiliated with LG).
  It is used only by `tools/generate_viewer_models.py` to show the three monitors mounted
  on the sim rig's monitor stand.

- `src/rsl_10s_mkii/` is a synced copy of the first-party Fortney **RSL Speedwoofer 10S
  MKII** open reference CAD package from the sibling `rsl-speedwoofer-10s-mkii` repository,
  vendored at commit `ca50469` (geometry CERN-OHL-S-2.0, Python scripts/tests GPL-3.0-only;
  unofficial, not affiliated with RSL Speakers). It is used only by
  `tools/generate_viewer_models.py` / `sim_rig.subwoofer` to show the subwoofer on the floor
  beside the motion platform.

Add a row here with source and license before adding any third-party CAD, images or code.
