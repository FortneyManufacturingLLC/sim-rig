# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed CAD exports for the Fractal Design Torrent.

Run from the repository root:

    uv run python -m fractal_torrent.export

Writes under ``exports/``:

* ``torrent.step``                    - default Solid case (steel panels, 122 solids)
* ``variants/<variant>.step``         - ``tg`` (glass both sides) and ``tg-left``
                                        (glass left / steel right) assemblies
* ``variants/<variant>.bom.json``     - BOM for those variants
* ``parts/<part-key>.step``           - one STEP per unique part key across all
                                        variants (20 files, including glass-panel)
* ``fit/torrent-fit.json``            - published-spec check report
* ``fit/clearance-zones.json``        - GPU / CPU-cooler / PSU clearance boxes
* ``bom.json``, ``metrics.json``      - bill of materials and geometry metrics

The reusable CAD workflow reruns this module and fails when the committed
files differ, so all outputs are deterministic.
"""
from __future__ import annotations

import json
from pathlib import Path

from build123d import Compound
from fortney_cad import export_step, shape_metrics

from .fit import check_torrent
from .model import bom_from_instances, build_instances
from .params import CASE_ENVELOPES, TORRENT, VARIANTS

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"
PARTS = EXPORTS / "parts"
FIT = EXPORTS / "fit"
VARIANTS_DIR = EXPORTS / "variants"


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    spec = TORRENT
    EXPORTS.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    FIT.mkdir(parents=True, exist_ok=True)
    VARIANTS_DIR.mkdir(parents=True, exist_ok=True)

    part_metrics: dict[str, dict] = {}
    variant_metrics: dict[str, dict] = {}
    for key, vspec in VARIANTS.items():
        instances = build_instances(vspec)
        parts: dict[str, object] = {}
        for inst in instances:
            parts.setdefault(inst.part_key, inst.body)

        # Export new part STEP files first: a body cannot be re-exported once
        # it has been assembled into the Compound below.
        for part_key in sorted(parts):
            if part_key in part_metrics:
                continue
            export_step(parts[part_key], PARTS / f"{part_key}.step")
            part_metrics[part_key] = shape_metrics(parts[part_key])
            print(f"wrote exports/parts/{part_key}.step ({part_metrics[part_key]['volume_mm3']:.1f} mm^3)")

        label = "fractal-design-torrent" if key == "solid" else f"fractal-design-torrent-{key}"
        assembly = Compound(children=[inst.body for inst in instances], label=label)
        variant_metrics[key] = shape_metrics(assembly)
        if key == "solid":
            export_step(assembly, EXPORTS / "torrent.step")
            _write_json(EXPORTS / "bom.json", bom_from_instances(instances))
            print(f"wrote exports/torrent.step and exports/bom.json ({len(assembly.solids())} solids)")
        else:
            export_step(assembly, VARIANTS_DIR / f"{key}.step")
            _write_json(VARIANTS_DIR / f"{key}.bom.json", bom_from_instances(instances))
            print(
                f"wrote exports/variants/{key}.step and {key}.bom.json "
                f"({len(assembly.solids())} solids, {vspec.name})"
            )

    report = check_torrent(spec)
    _write_json(FIT / "torrent-fit.json", report.to_dict())
    _write_json(
        FIT / "clearance-zones.json",
        {
            "case": spec.key,
            "frame": "case frame: X across (0..242), Y front->rear (0..544), Z up (0..530), mm",
            "zones": report.zones,
        },
    )
    print(
        f"wrote exports/fit/torrent-fit.json ({'ok' if report.ok else 'ERRORS'}) and clearance-zones.json"
    )

    metrics = {
        "torrent": variant_metrics["solid"],
        "variants": {
            key: {
                "name": VARIANTS[key].name,
                "left_panel_material": VARIANTS[key].left_panel_material,
                "right_panel_material": VARIANTS[key].right_panel_material,
                **variant_metrics[key],
            }
            for key in sorted(VARIANTS)
        },
        "parts": part_metrics,
        "family_envelopes": {
            key: {
                "name": env.name,
                "width_mm": env.width_mm,
                "depth_mm": env.depth_mm,
                "height_mm": env.height_mm,
                "net_weight_kg": env.net_weight_kg,
            }
            for key, env in sorted(CASE_ENVELOPES.items())
        },
    }
    _write_json(EXPORTS / "metrics.json", metrics)
    print(f"wrote exports/metrics.json ({len(part_metrics)} unique parts, {len(VARIANTS)} variants)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
