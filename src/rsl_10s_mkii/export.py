# SPDX-License-Identifier: GPL-3.0-only
"""Regenerate the committed CAD exports for the RSL Speedwoofer 10S MKII.

Run from the repository root:

    uv run python -m rsl_10s_mkii.export

Writes under ``exports/``:

* ``rsl-10s-mkii.step``              - grille-off assembly (published envelope, driver visible)
* ``rsl-10s-mkii-with-grille.step``  - grille-on assembly
* ``parts/<part-key>.step``          - one STEP per unique part key (45 files)
* ``bom.json`` / ``bom-with-grille.json`` - bills of materials
* ``fit/fit-report.json``            - published-spec check report + datums
* ``fit/clearance-zones.json``       - envelopes, port / grille / wall-clearance boxes
* ``metrics.json``                   - geometry metrics for assemblies and parts

The reusable CAD workflow reruns this module and fails when the committed
files differ, so all outputs are deterministic.
"""
from __future__ import annotations

import json
from pathlib import Path

from build123d import Compound
from fortney_cad import export_step, shape_metrics

from .body import build_instances
from .fit import check_rsl
from .model import bom_from_instances
from .params import DEFAULT_FINISH, SPEC, VARIANTS

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"
PARTS = EXPORTS / "parts"
FIT = EXPORTS / "fit"


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    spec = SPEC
    EXPORTS.mkdir(parents=True, exist_ok=True)
    PARTS.mkdir(parents=True, exist_ok=True)
    FIT.mkdir(parents=True, exist_ok=True)

    # One geometry build covers both grille configurations and every finish.
    instances = build_instances(spec, include_grille=True)
    base_instances = [inst for inst in instances if inst.group != "grille"]
    grille_instances = [inst for inst in instances if inst.group == "grille"]

    parts: dict[str, object] = {}
    for inst in instances:
        parts.setdefault(inst.part_key, inst.body)

    part_metrics: dict[str, dict] = {}
    for key in sorted(parts):
        part = parts[key]
        export_step(part, PARTS / f"{key}.step")
        part_metrics[key] = shape_metrics(part)
        print(f"wrote exports/parts/{key}.step ({part_metrics[key]['volume_mm3']:.1f} mm^3)")

    # Measure the grille-off compound before building the grille-on compound:
    # build123d reparents the shared child shapes when a second Compound claims
    # them, which would otherwise leave the first assembly holding one child.
    base_assembly = Compound(children=[inst.body for inst in base_instances], label="rsl-speedwoofer-10s-mkii")
    base_solids = len(base_assembly.solids())
    base_metrics = shape_metrics(base_assembly)
    export_step(base_assembly, EXPORTS / "rsl-10s-mkii.step")

    with_grille = Compound(
        children=[inst.body for inst in base_instances + grille_instances],
        label="rsl-speedwoofer-10s-mkii-with-grille",
    )
    with_grille_solids = len(with_grille.solids())
    with_grille_metrics = shape_metrics(with_grille)
    export_step(with_grille, EXPORTS / "rsl-10s-mkii-with-grille.step")
    print(
        f"wrote exports/rsl-10s-mkii.step ({base_solids} solids) and "
        f"exports/rsl-10s-mkii-with-grille.step ({with_grille_solids} solids)"
    )

    _write_json(EXPORTS / "bom.json", bom_from_instances(base_instances))
    _write_json(EXPORTS / "bom-with-grille.json", bom_from_instances(instances))

    report = check_rsl(spec, instances=instances)
    _write_json(FIT / "fit-report.json", report.to_dict())
    _write_json(
        FIT / "clearance-zones.json",
        {
            "product": spec.key,
            "frame": "+X right seen from front, +Y rearward, +Z up from floor; mm",
            "envelopes": report.envelopes_mm,
            "rear_wall_clearance_mm": round(spec.rear_wall_clearance_mm, 2),
            "notes": [
                "Published 381 x 400.05 x 393.7 mm envelope is the cabinet with feet, grille off, measured from the baffle plane.",
                "Driver surround protrudes 24 mm ahead of the baffle plane; the controls protrude 17.4 mm behind the rear panel.",
                "Removable grille adds 30 mm at the front and covers the baffle down to the curved plinth lip.",
                "RSL recommends 4-5 in (102-127 mm) behind the rear panel for the rear slot port; the zone uses 5 in.",
            ],
        },
    )
    print(f"wrote exports/fit/fit-report.json ({'ok' if report.ok else 'ERRORS'}) and clearance-zones.json")
    for check in report.checks:
        print(f"  [{'ok' if check.ok else 'FAIL'}] {check.name}: {check.detail}")

    metrics = {
        "rsl-10s-mkii": base_metrics,
        "with-grille": with_grille_metrics,
        "parts": part_metrics,
        "instances": {"without_grille": len(base_instances), "with_grille": len(instances)},
        "unique_parts": len(parts),
        "finishes": {
            key: {
                "name": variant.name,
                "cabinet_color": variant.cabinet_color,
                "grille_color": variant.grille_color,
                "plinth_color": variant.plinth_color,
                "logo_color": variant.logo_color,
                "cabinet_hex": variant.cabinet_hex,
                "grille_hex": variant.grille_hex,
            }
            for key, variant in sorted(VARIANTS.items())
        },
        "default_finish": DEFAULT_FINISH,
        "envelopes_mm": report.envelopes_mm,
    }
    _write_json(EXPORTS / "metrics.json", metrics)
    print(f"wrote exports/metrics.json ({len(parts)} unique parts, {len(VARIANTS)} finishes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
