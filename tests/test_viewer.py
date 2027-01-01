# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the interactive hardware-viewer assets and manifest."""
from __future__ import annotations

import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "viewer.json"
MODEL = ROOT / "models" / "sim-rig.glb"

EXPECTED_NODES = {
    "base_frame",
    "deck_crossbars",
    "deck_plates",
    "uprights_existing",
    "wheel_mount",
    "upper_beams",
    "upper_front_crossmember",
    "front_uprights",
    "second_deck",
    "monitor_setup",
    "plexi_panels",
    "upright_rear",
    "rs_bottom_assembly",
    "rs_vertical_actuators",
    "monitor_shells",
    "monitor_screens",
    "monitor_accents",
    "top_monitor_shells",
    "top_monitor_screens",
    "top_monitor_accents",
    "subwoofer",
}


def _glb_node_names(path: Path) -> set[str]:
    blob = path.read_bytes()
    assert blob[:4] == b"glTF", f"{path} is not a binary GLB"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    document = json.loads(blob[20 : 20 + chunk_length])
    return {node.get("name") for node in document.get("nodes", []) if node.get("name")}


def test_glb_contains_all_nodes() -> None:
    assert MODEL.is_file(), f"missing {MODEL}"
    assert _glb_node_names(MODEL) >= EXPECTED_NODES


def test_manifest_covers_nodes() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "fortney.hardware-viewer/v1"
    controls = {c["id"]: c for c in manifest["controls"]}
    layers = manifest["layers"]
    seen = set()
    gates = set()
    for layer in layers:
        nodes = layer.get("nodes") or [layer["node"]]
        assert nodes
        assert set(nodes) <= EXPECTED_NODES
        assert layer["glb"] == "models/sim-rig.glb"
        true_gates = [cid for cid, expected in layer["when"].items() if expected is True]
        assert len(true_gates) == 1, f"layer {layer['id']} must be gated by exactly one enabled control"
        gate = true_gates[0]
        assert gate in controls
        assert gate not in gates, f"control {gate} gates more than one layer"
        gates.add(gate)
        assert not (set(nodes) & seen), f"layer {layer['id']} duplicates nodes"
        seen.update(nodes)
    assert seen == EXPECTED_NODES
    assert gates == set(controls)
    # The fourth monitor is a single control-backed layer covering three material nodes.
    assert controls["show_top_monitor"]["type"] == "checkbox"
    top_layer = next(layer for layer in layers if layer["id"] == "top_monitor")
    assert top_layer["nodes"] == [
        "top_monitor_shells",
        "top_monitor_screens",
        "top_monitor_accents",
    ]
    assert top_layer["when"] == {"show_top_monitor": True}


def test_presets_are_valid_control_values() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"]: c for c in manifest["controls"]}
    assert len(manifest["presets"]) >= 2
    for preset in manifest["presets"]:
        assert "show_rs_vertical_actuators" in preset["controls"]
        assert "show_rs_bottom_assembly" in preset["controls"]
        assert "show_top_monitor" in preset["controls"]
        assert set(preset["controls"]) == set(controls)
        for cid, value in preset["controls"].items():
            control = controls[cid]
            if control["type"] == "select":
                assert value in {o["value"] for o in control["options"]}
            else:
                assert isinstance(value, bool)


def test_built_viewer_pages_exist() -> None:
    for rel in ("docs/index.html", "exports/sim-rig-viewer.html"):
        page = ROOT / rel
        assert page.is_file() and page.stat().st_size > 1_000_000
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert "Fortney Sim Rig" in text or "Fortney <span>Sim Rig</span>" in text
        assert "viewer" in text.lower()
