# SPDX-License-Identifier: GPL-3.0-only
"""Generate the GLB asset for the shared FortneyMFG hardware viewer.

The viewer engine lives in https://github.com/FortneyManufacturingLLC/hardware-viewer;
this repository supplies ``viewer.json``, the GLB model under ``models/`` and the
built self-contained page under ``docs/index.html``.

Run from the repository root::

    uv run python tools/generate_viewer_models.py

One GLB is written with world-placed nodes for the baseline chassis and the
superstructure/rebuild parts: ``base_frame``, ``deck_crossbars``, ``deck_plates``,
``uprights_existing``, ``wheel_mount``, ``upper_beams``,
``upper_front_crossmember``, ``front_uprights``, ``second_deck``,
``monitor_setup``, ``plexi_panels``, ``upright_rear``, the eRacing-Lab
RS ULTIMATE Gen 2 motion kit underneath (``rs_bottom_assembly`` and
``rs_vertical_actuators``), three LG 27GP83B-B monitors on the stand arms
(``monitor_shells``, ``monitor_screens``, ``monitor_accents``), a fourth
monitor stacked above the centre one and pitched at the lower-array convergence
point (``top_monitor_shells``, ``top_monitor_screens``, ``top_monitor_accents``),
and the RSL Speedwoofer 10S MKII on the floor (``subwoofer``).  The Fortney
additions are coloured orange/gold, the donor monitor stand blue, the
plexiglass panels cyan, the rear uprights orange, the RS kit dark anodised /
dark red, the monitors black plastic / glass / red accents and the subwoofer
black.
"""
from __future__ import annotations

import argparse
import struct
import tempfile
from pathlib import Path

import numpy as np
from build123d import export_stl
from pygltflib import (
    GLTF2,
    Accessor,
    Asset,
    Attributes,
    Buffer,
    BufferView,
    Material,
    Mesh,
    Node,
    PbrMetallicRoughness,
    Primitive,
    Scene,
)

from sim_rig.model import _placed, build_instances, monitor_array_layout, top_monitor_placement
from sim_rig.params import VARIANTS
from sim_rig.subwoofer import subwoofer_parts
from rs_ultimate.attach import (
    RIG_BOTTOM_ASSEMBLY_NODE,
    RIG_VERTICAL_ACTUATORS_NODE,
    rs_nodes_in_tk_frame,
)
from lg_27gp83b import SPEC as MONITOR_SPEC
from lg_27gp83b.body import build_head_instances as build_monitor_instances

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

NODE_ORDER = (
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
)

#: Instance names grouped into viewer nodes.
NODE_MEMBERS: dict[str, tuple[str, ...]] = {
    "base_frame": (
        "rail-left-40120",
        "crossmember-40120-20",
        "rail-right-40120",
        "crossmember-40120-1430",
        "crossmember-40120-470",
    ),
    "deck_crossbars": ("deck-crossbar-4040-1", "deck-crossbar-4040-2"),
    "deck_plates": ("side-plate-left", "side-plate-right", "deck-top-plate"),
    "uprights_existing": ("upright-shared-left", "upright-shared-right"),
    "wheel_mount": (
        "wheel-mount-plate",
        "wheel-mount-bracket-left",
        "wheel-mount-bracket-right",
    ),
    "upper_beams": ("upper-beam-left", "upper-beam-right"),
    "upper_front_crossmember": ("upper-front-crossmember",),
    "front_uprights": ("upright-front-left", "upright-front-right"),
    "second_deck": (
        "inverted-deck-crossbar-1",
        "inverted-deck-crossbar-2",
        "inverted-deck-side-left",
        "inverted-deck-side-right",
        "inverted-deck-top-plate",
    ),
    "monitor_setup": (),  # every instance whose name starts with "monitor-"
    "plexi_panels": (),  # every instance whose name starts with \"plexi-\"
    "upright_rear": ("upright-rear-left", "upright-rear-right"),
}

# node -> (material name, linear RGB, metallic, roughness)
MATERIALS: dict[str, tuple[str, tuple[float, float, float], float, float]] = {
    "base_frame": ("frame_black_anodized", (0.045, 0.048, 0.053), 0.78, 0.42),
    "deck_crossbars": ("crossbar_black", (0.068, 0.072, 0.078), 0.78, 0.42),
    "deck_plates": ("deck_black", (0.030, 0.032, 0.037), 0.75, 0.40),
    "uprights_existing": ("uprights_black", (0.055, 0.058, 0.065), 0.78, 0.42),
    "wheel_mount": ("wheel_mount_steel", (0.13, 0.14, 0.16), 0.65, 0.44),
    "upper_beams": ("donor_orange_anodized", (0.72, 0.34, 0.08), 0.60, 0.38),
    "upper_front_crossmember": ("donor_orange_anodized", (0.72, 0.34, 0.08), 0.60, 0.38),
    "front_uprights": ("donor_orange_anodized", (0.72, 0.34, 0.08), 0.60, 0.38),
    "second_deck": ("second_deck_gold", (0.78, 0.48, 0.10), 0.58, 0.40),
    "monitor_setup": ("monitor_blue_anodized", (0.06, 0.23, 0.52), 0.62, 0.40),
    "plexi_panels": ("plexi_cyan", (0.10, 0.58, 0.66), 0.10, 0.18),
    "upright_rear": ("donor_orange_anodized", (0.72, 0.34, 0.08), 0.60, 0.38),
    "rs_bottom_assembly": ("rs_ultimate_black", (0.050, 0.052, 0.058), 0.70, 0.42),
    "rs_vertical_actuators": ("rs_ultimate_red", (0.30, 0.045, 0.040), 0.62, 0.40),
    "monitor_shells": ("lg27gp83b_shell_black_plastic", (0.040, 0.042, 0.048), 0.10, 0.52),
    "monitor_screens": ("lg27gp83b_screen_glass", (0.018, 0.050, 0.085), 0.00, 0.18),
    "monitor_accents": ("lg27gp83b_accent_red", (0.520, 0.030, 0.030), 0.00, 0.35),
    "top_monitor_shells": ("lg27gp83b_shell_black_plastic", (0.040, 0.042, 0.048), 0.10, 0.52),
    "top_monitor_screens": ("lg27gp83b_screen_glass", (0.018, 0.050, 0.085), 0.00, 0.18),
    "top_monitor_accents": ("lg27gp83b_accent_red", (0.520, 0.030, 0.030), 0.00, 0.35),
    "subwoofer": ("rsl_10s_mkii_black", (0.040, 0.040, 0.044), 0.08, 0.55),
}


def _node_shapes():
    """World-placed shapes for every viewer node (X across, Y to pedal end, Z up)."""
    instances = build_instances(VARIANTS["standard"])
    by_name = {inst.name: inst.body for inst in instances}
    out = {}
    for node, names in NODE_MEMBERS.items():
        if node == "plexi_panels":
            out[node] = [inst.body for inst in instances if inst.name.startswith("plexi-")]
            continue
        if node == "monitor_setup":
            out[node] = [inst.body for inst in instances if inst.name.startswith("monitor-")]
            continue
        missing = [name for name in names if name not in by_name]
        if missing:
            raise KeyError(f"viewer node {node!r} references missing instances {missing}")
        out[node] = [by_name[name] for name in names]
    # eRacing-Lab RS ULTIMATE Gen 2 mounted under the rig (vendored rs_ultimate
    # attach helper returns both groups in the TK Racing Pro / sim-rig frame).
    rs_nodes = rs_nodes_in_tk_frame()
    out["rs_bottom_assembly"] = list(rs_nodes[RIG_BOTTOM_ASSEMBLY_NODE])
    out["rs_vertical_actuators"] = list(rs_nodes[RIG_VERTICAL_ACTUATORS_NODE])
    # Three LG 27GP83B-B monitors mounted on the VESA plates via the solved
    # 45-degree touch layout (2 in undrawn mount gap + 10 mm cable spacer).
    layout = monitor_array_layout(VARIANTS["standard"])
    monitor_nodes: dict[str, list] = {"monitor_shells": [], "monitor_screens": [], "monitor_accents": []}
    for place in layout.placements.values():
        for inst in build_monitor_instances(MONITOR_SPEC):
            body = _placed(inst.body, place.monitor_origin, *place.monitor_frame)
            if inst.group == "shell":
                monitor_nodes["monitor_shells"].append(body)
            elif inst.group == "screen":
                monitor_nodes["monitor_screens"].append(body)
            else:
                monitor_nodes["monitor_accents"].append(body)
    out.update(monitor_nodes)
    # Fourth LG 27GP83B-B stacked 10 mm above the centre monitor, pitched down
    # 25.7 deg so its screen normal passes through the lower array's convergence
    # point. Viewer-only; no mount/bracket is modeled yet.
    top_place = top_monitor_placement(VARIANTS["standard"])
    top_nodes: dict[str, list] = {
        "top_monitor_shells": [],
        "top_monitor_screens": [],
        "top_monitor_accents": [],
    }
    for inst in build_monitor_instances(MONITOR_SPEC):
        body = _placed(inst.body, top_place.origin, *top_place.frame)
        if inst.group == "shell":
            top_nodes["top_monitor_shells"].append(body)
        elif inst.group == "screen":
            top_nodes["top_monitor_screens"].append(body)
        else:
            top_nodes["top_monitor_accents"].append(body)
    out.update(top_nodes)
    # RSL Speedwoofer 10S MKII on the floor front-right of the motion platform.
    out["subwoofer"] = subwoofer_parts(VARIANTS["standard"])
    return out


def _tessellate(shapes, linear_mm: float, angular: float):
    """Return (positions Nx3, normals Nx3) in glTF Y-up metre frame."""
    positions = []
    normals = []
    solids: list = []
    for shape in shapes:
        solid_list = shape.solids()
        solids.extend(solid_list if solid_list else [shape])
    with tempfile.TemporaryDirectory(prefix="sim-rig-viewer-") as tmp:
        for index, solid in enumerate(solids):
            stl_path = Path(tmp) / f"shape_{index}.stl"
            export_stl(solid, str(stl_path), tolerance=linear_mm, angular_tolerance=angular)
            blob = stl_path.read_bytes()
            count = struct.unpack_from("<I", blob, 80)[0]
            records = np.frombuffer(
                blob,
                dtype=np.dtype(
                    [("normal", "<f4", (3,)), ("verts", "<f4", (3, 3)), ("attr", "<u2")]
                ),
                count=count,
                offset=84,
            )
            pts = records["verts"].astype(np.float64).reshape(-1, 3)
            nrm = records["normal"].astype(np.float64)
            # model mm (X across, Y to pedal end, Z up) -> glTF metres (Y up, -Z = rear)
            gpts = np.column_stack([pts[:, 0], pts[:, 2], -pts[:, 1]]) / 1000.0
            gn = np.column_stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]])
            positions.append(gpts)
            normals.append(np.repeat(gn, 3, axis=0))
    pos = np.vstack(positions).astype(np.float32)
    nrm = np.vstack(normals).astype(np.float32)
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return pos, nrm.astype(np.float32)


def write_glb(path: Path, linear_mm: float, angular: float) -> None:
    g = GLTF2()
    blob = bytearray()

    def add_view(data: bytes, target: int) -> int:
        while len(blob) % 4:
            blob.append(0)
        offset = len(blob)
        blob.extend(data)
        g.bufferViews.append(
            BufferView(buffer=0, byteOffset=offset, byteLength=len(data), target=target)
        )
        return len(g.bufferViews) - 1

    node_shapes = _node_shapes()
    root_children = []
    tri_total = 0
    material_cache: dict[str, int] = {}
    for node_name in NODE_ORDER:
        mat_name, rgb, metallic, roughness = MATERIALS[node_name]
        pos, nrm = _tessellate(node_shapes[node_name], linear_mm, angular)
        tri_total += len(pos) // 3
        pv = add_view(pos.tobytes(), 34962)
        nv = add_view(nrm.tobytes(), 34962)
        g.accessors.append(
            Accessor(
                bufferView=pv,
                componentType=5126,
                count=len(pos),
                type="VEC3",
                min=[float(v) for v in pos.min(axis=0)],
                max=[float(v) for v in pos.max(axis=0)],
            )
        )
        g.accessors.append(
            Accessor(bufferView=nv, componentType=5126, count=len(nrm), type="VEC3")
        )
        if mat_name not in material_cache:
            g.materials.append(
                Material(
                    name=mat_name,
                    pbrMetallicRoughness=PbrMetallicRoughness(
                        baseColorFactor=[rgb[0], rgb[1], rgb[2], 1.0],
                        metallicFactor=metallic,
                        roughnessFactor=roughness,
                    ),
                    doubleSided=True,
                )
            )
            material_cache[mat_name] = len(g.materials) - 1
        g.meshes.append(
            Mesh(
                name=f"{node_name}_mesh",
                primitives=[
                    Primitive(
                        attributes=Attributes(
                            POSITION=len(g.accessors) - 2, NORMAL=len(g.accessors) - 1
                        ),
                        material=material_cache[mat_name],
                        mode=4,
                    )
                ],
            )
        )
        g.nodes.append(Node(name=node_name, mesh=len(g.meshes) - 1))
        root_children.append(len(g.nodes) - 1)

    root_index = len(g.nodes)
    g.nodes.append(
        Node(
            name="fortney_sim_rig",
            children=root_children,
            extras={"product": "Fortney Sim Rig", "variant": "rebuild-concept-360"},
        )
    )
    g.scenes.append(Scene(name="fortney_sim_rig", nodes=[root_index]))
    g.scene = 0
    g.assets = [
        Asset(
            version="2.0",
            generator="sim-rig tools/generate_viewer_models.py",
        )
    ]
    g.buffers = [Buffer(byteLength=len(blob))]
    g.set_binary_blob(bytes(blob))
    path.parent.mkdir(parents=True, exist_ok=True)
    g.save_binary(str(path))
    print(
        f"wrote {path.relative_to(ROOT)} ({len(blob) / 1e6:.2f} MB, "
        f"{tri_total} triangles, {len(root_children)} nodes)"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--linear", type=float, default=0.6, help="linear tessellation tolerance (mm)")
    parser.add_argument("--angular", type=float, default=0.55, help="angular tolerance (rad)")
    args = parser.parse_args()
    write_glb(MODELS / "sim-rig.glb", args.linear, args.angular)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
