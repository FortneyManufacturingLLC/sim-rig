# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the interactive hardware-viewer assets, motion config and manifest."""
from __future__ import annotations

import json
import struct
from pathlib import Path

from sim_rig.pedals import V3I_NODE_NAMES

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "viewer.json"
MODEL = ROOT / "models" / "sim-rig.glb"
PEDAL_MODEL = ROOT / "models" / "ffb-pedal-v3i.glb"

RIG_NODES = {
    "base_frame",
    "deck_crossbars",
    "deck_plates",
    "uprights_existing",
    "wheel_mount",
    "upper_beams",
    "upper_front_crossmember",
    "front_uprights",
    "monitor_setup",
    "plexi_panels",
    "upright_rear",
    "seat_rails",
    "seat_sliders",
    "monitor_shells",
    "monitor_screens",
    "monitor_accents",
    "top_monitor_shells",
    "top_monitor_screens",
    "top_monitor_accents",
}

RS_NODES = {
    "bottom_frame",
    "upper_frame",
    "corner_brackets",
    "sliding_plates",
    "slick_tire_fl",
    "slick_tire_fr",
    "slick_tire_rr",
    "slick_tire_rl",
    "suspension_puck_fl",
    "suspension_puck_fr",
    "suspension_puck_rr",
    "suspension_puck_rl",
    "omni_pod",
    "pivot_bridge",
    "vertical_actuator_body_fl",
    "vertical_actuator_body_fr",
    "vertical_actuator_body_rr",
    "vertical_actuator_body_rl",
    "vertical_actuator_rod_fl",
    "vertical_actuator_rod_fr",
    "vertical_actuator_rod_rr",
    "vertical_actuator_rod_rl",
    "tl_actuator_rear_body",
    "tl_actuator_rear_rod",
    "tl_actuator_front_body",
    "tl_actuator_front_rod",
    "surge_actuator_body",
    "surge_actuator_rod",
    "actuator_upper_mounts",
    "actuator_lower_mounts",
}

SIDECAR_NODES = {
    "sidecar_frame",
    "rack_plate",
    "shelf_rails",
    "sidecar_plexi",
    "slide_rails",
    "torrent_body",
    "torrent_glass",
}

PEDAL_NODES = set(V3I_NODE_NAMES)
MAIN_NODES = RIG_NODES | RS_NODES | SIDECAR_NODES | {"subwoofer"}
EXPECTED_NODES = MAIN_NODES | PEDAL_NODES
assert len(MAIN_NODES) == 57 and len(PEDAL_NODES) == 14 and len(EXPECTED_NODES) == 71

EXPECTED_MOTION: dict[str, str] = {node: "rig" for node in RIG_NODES | PEDAL_NODES}
EXPECTED_MOTION.update(
    {
        "upper_frame": "upper",
        "omni_pod": "centre",
        "pivot_bridge": "centre",
        "actuator_upper_mounts": "upper",
        "tl_actuator_rear_body": "tl_rear_body",
        "tl_actuator_rear_rod": "tl_rear_rod",
        "tl_actuator_front_body": "tl_front_body",
        "tl_actuator_front_rod": "tl_front_rod",
        "surge_actuator_body": "surge_body",
        "surge_actuator_rod": "surge_rod",
    }
)
for _k in ("fl", "fr", "rr", "rl"):
    EXPECTED_MOTION[f"slick_tire_{_k}"] = f"upper_corner_{_k}"
    EXPECTED_MOTION[f"suspension_puck_{_k}"] = f"upper_corner_{_k}"
    EXPECTED_MOTION[f"vertical_actuator_body_{_k}"] = f"rig_corner_{_k}"
    EXPECTED_MOTION[f"vertical_actuator_rod_{_k}"] = f"rod_{_k}"

# RS bottom layer, corner brackets, sliding plates, lower mounts, subwoofer and sidecar stay fixed.
STATIC_NODES = (
    {"bottom_frame", "corner_brackets", "sliding_plates", "actuator_lower_mounts", "subwoofer"}
    | SIDECAR_NODES
)


def _glb_document(path: Path) -> dict:
    blob = path.read_bytes()
    assert blob[:4] == b"glTF", f"{path} is not a binary GLB"
    chunk_length = struct.unpack_from("<I", blob, 12)[0]
    return json.loads(blob[20 : 20 + chunk_length])


def _mesh_nodes(path: Path) -> set[str]:
    document = _glb_document(path)
    return {n.get("name") for n in document.get("nodes", []) if "mesh" in n}


def test_glbs_contain_all_nodes() -> None:
    assert MODEL.is_file() and PEDAL_MODEL.is_file()
    assert _mesh_nodes(MODEL) == MAIN_NODES
    assert _mesh_nodes(PEDAL_MODEL) == PEDAL_NODES


def test_manifest_covers_nodes_and_motion_groups() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert manifest["schema"] == "fortney.hardware-viewer/v1"
    controls = {c["id"]: c for c in manifest["controls"]}
    layers = manifest["layers"]
    assert len(controls) == 44
    assert len(layers) == 56
    seen: set[str] = set()
    gates: set[str] = set()
    actual_motion: dict[str, str | None] = {}
    for layer in layers:
        nodes = layer.get("nodes") or [layer["node"]]
        assert nodes and set(nodes) <= EXPECTED_NODES
        assert layer["glb"] in ("models/sim-rig.glb", "models/ffb-pedal-v3i.glb")
        if layer["glb"] == "models/ffb-pedal-v3i.glb":
            assert layer["id"] == "v3i_pedals"
            assert set(nodes) == PEDAL_NODES
        else:
            assert set(nodes) <= MAIN_NODES
        true_gates = [cid for cid, expected in layer["when"].items() if expected is True]
        assert len(true_gates) == 1, f"layer {layer['id']} must be gated by exactly one enabled control"
        gate = true_gates[0]
        assert gate in controls
        assert not (set(nodes) & seen), f"layer {layer['id']} duplicates nodes"
        gates.add(gate)
        seen.update(nodes)
        for node in nodes:
            actual_motion[node] = layer.get("motion")
    assert seen == EXPECTED_NODES
    assert gates == set(controls), "every checkbox control must gate at least one layer"
    assert actual_motion == {**EXPECTED_MOTION, **{node: None for node in STATIC_NODES}}
    # The fourth monitor is still a single control-backed layer covering three material nodes.
    top_layer = next(layer for layer in layers if layer["id"] == "top_monitor")
    assert top_layer["nodes"] == [
        "top_monitor_shells",
        "top_monitor_screens",
        "top_monitor_accents",
    ]
    assert top_layer["when"] == {"show_top_monitor": True}
    assert top_layer["motion"] == "rig"
    pedal_layer = next(layer for layer in layers if layer["id"] == "v3i_pedals")
    assert pedal_layer["glb"] == "models/ffb-pedal-v3i.glb"
    assert pedal_layer["when"] == {"show_v3i_pedals": True}
    assert pedal_layer["motion"] == "rig"


def test_manifest_covers_new_rig_seat_rs_sidecar_and_pedal_controls() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"] for c in manifest["controls"]}
    for cid in (
        "show_seat_rails",
        "show_seat_sliders",
        "show_v3i_pedals",
        "show_sidecar_frame",
        "show_rack_plate",
        "show_shelf_rails",
        "show_sidecar_plexi",
        "show_slide_rails",
        "show_torrent_body",
        "show_torrent_glass",
        "show_rs_upper_frame",
        "show_rs_vertical_actuator_bodies",
        "show_rs_surge_actuator_body",
    ):
        assert cid in controls
    for removed in ("show_second_deck", "show_rs_bottom_assembly", "show_rs_vertical_actuators"):
        assert removed not in controls


def test_motion_config_and_driver_script() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    motion = manifest["motion"]
    assert motion["script"] == "tools/motion.js"
    script = (ROOT / motion["script"]).read_text(encoding="utf-8")
    assert "FORTNEY_VIEWER_MOTION" in script
    assert "const RS_ORIGIN_MM = [290, 550, -300];" in script
    assert "function toRigGltf(m)" in script
    assert [s["id"] for s in motion["sliders"]] == [
        "heave",
        "pitch",
        "roll",
        "surge",
        "sway",
        "yaw",
        "spanX",
        "frontY",
    ]
    assert motion["sliders"][6]["default"] == 752.0
    assert motion["sliders"][7]["default"] == 1060.0
    assert motion["sliders"][7]["min"] == 1060.0 and motion["sliders"][7]["max"] == 1410.0


def test_presets_are_valid_control_values_and_motion() -> None:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    controls = {c["id"]: c for c in manifest["controls"]}
    sliders = {s["id"]: s for s in manifest["motion"]["sliders"]}
    assert len(manifest["presets"]) == 16
    assert any("motion" in preset for preset in manifest["presets"])
    for preset in manifest["presets"]:
        assert set(preset["controls"]) == set(controls), f"preset {preset['id']} controls mismatch"
        for cid, value in preset["controls"].items():
            assert controls[cid]["type"] == "checkbox"
            assert isinstance(value, bool)
        for sid, value in preset.get("motion", {}).items():
            assert sid in sliders, f"preset {preset['id']} uses unknown motion slider {sid}"
            assert sliders[sid]["min"] <= value <= sliders[sid]["max"]
    ids = {p["id"] for p in manifest["presets"]}
    assert {"rebuild-concept", "sidecar-motion", "v3i-pedals-focus", "motion-lean-back", "motion-heave-up", "front-upright"} <= ids
    assert "pedal-deck-focus" not in ids
    assert not any("spanY" in preset.get("motion", {}) for preset in manifest["presets"])
    default = next(p for p in manifest["presets"] if p["id"] == "rebuild-concept")
    assert all(default["controls"].values())  # everything visible by default
    focus = next(p for p in manifest["presets"] if p["id"] == "v3i-pedals-focus")
    assert focus["controls"]["show_v3i_pedals"] is True
    front = next(p for p in manifest["presets"] if p["id"] == "front-upright")
    assert front["motion"] == {"spanX": 752.0, "frontY": 1410.0}


def test_built_viewer_pages_exist() -> None:
    for rel in ("docs/index.html", "exports/sim-rig-viewer.html"):
        page = ROOT / rel
        assert page.is_file() and page.stat().st_size > 1_000_000
        text = page.read_text(encoding="utf-8", errors="ignore")
        assert "Fortney Sim Rig" in text or "Fortney <span>Sim Rig</span>" in text
        assert "Sim-Rig-Sidecar" in text
        assert "V3I" in text
        assert "FORTNEY_VIEWER_MOTION" in text
        assert "viewer" in text.lower()
