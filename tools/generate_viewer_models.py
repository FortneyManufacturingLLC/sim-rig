# SPDX-License-Identifier: GPL-3.0-only
"""Generate the GLB asset for the shared FortneyMFG hardware viewer.

The viewer engine lives in https://github.com/FortneyManufacturingLLC/hardware-viewer;
this repository supplies ``viewer.json``, the GLB model under ``models/`` and the
built self-contained page under ``docs/index.html``.

Run from the repository root::

    uv run python tools/generate_viewer_models.py

One GLB is written with world-placed nodes for the baseline chassis and the
superstructure/rebuild parts (``base_frame`` ... ``upright_rear``), the ported
``tk-racing-pro`` seat hardware (``seat_rails``, ``seat_sliders``), three
LG 27GP83B-B monitors on the stand arms plus the flipped fourth top monitor,
the eRacing-Lab RS ULTIMATE Gen 2 motion kit split into motion-grouped nodes
(``bottom_frame``, ``upper_frame``, per-corner slick tyres / pucks / vertical
actuator bodies + rods, Omni Pod, pivot bridge, TL + surge actuator bodies and
rods, upper/lower mounts), the RSL Speedwoofer 10S MKII on the floor
(``subwoofer``), and the 7 Sim-Rig-Sidecar nodes (``sidecar_frame``,
``rack_plate``, ``shelf_rails``, ``sidecar_plexi``, ``slide_rails``,
``torrent_body``, ``torrent_glass``).  The Fortney additions are coloured
orange/gold, the donor monitor stand blue, the plexiglass panels cyan, the
rear uprights orange, the RS kit dark anodised / dark red, the monitors black
plastic / glass / red accents, the subwoofer black and the sidecar raw silver
with translucent clear plexi and a charcoal Torrent.
"""
from __future__ import annotations

import argparse
import struct
import tempfile
from pathlib import Path

import numpy as np
from build123d import Location, export_stl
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
from sim_rig.seat import build_seat_pull_handle, build_seat_rails, build_seat_sliders
from sim_rig.sidecar import SIDECAR_NODES, sidecar_nodes
from sim_rig.subwoofer import subwoofer_parts
from rs_ultimate.attach import TK_RACING_PRO_OFFSET_MM
from rs_ultimate.model import build_instances as build_rs_instances
from rs_ultimate.params import RS
from lg_27gp83b import SPEC as MONITOR_SPEC
from lg_27gp83b.body import build_head_instances as build_monitor_instances

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

#: RS ULTIMATE corner suffix -> short viewer key.
CORNER_KEYS: dict[str, str] = {
    "front-left": "fl",
    "front-right": "fr",
    "rear-right": "rr",
    "rear-left": "rl",
}

#: RS ULTIMATE sidebar categories -> GLB node names (mirrors rs-ultimate @ 2b93f1d).
RS_LAYER_NODES: dict[str, tuple[str, ...]] = {
    "bottom_frame": ("bottom_frame",),
    "upper_frame": ("upper_frame",),
    "corner_brackets": ("corner_brackets",),
    "sliding_plates": ("sliding_plates",),
    "slick_tires": tuple(f"slick_tire_{k}" for k in CORNER_KEYS.values()),
    "suspension_pucks": tuple(f"suspension_puck_{k}" for k in CORNER_KEYS.values()),
    "omni_pod": ("omni_pod",),
    "pivot_bridge": ("pivot_bridge",),
    "vertical_actuator_bodies": tuple(f"vertical_actuator_body_{k}" for k in CORNER_KEYS.values()),
    "vertical_actuator_rods": tuple(f"vertical_actuator_rod_{k}" for k in CORNER_KEYS.values()),
    "tl_actuator_rear_body": ("tl_actuator_rear_body",),
    "tl_actuator_rear_rod": ("tl_actuator_rear_rod",),
    "tl_actuator_front_body": ("tl_actuator_front_body",),
    "tl_actuator_front_rod": ("tl_actuator_front_rod",),
    "surge_actuator_body": ("surge_actuator_body",),
    "surge_actuator_rod": ("surge_actuator_rod",),
    "actuator_upper_mounts": ("actuator_upper_mounts",),
    "actuator_lower_mounts": ("actuator_lower_mounts",),
}
RS_NODE_ORDER = tuple(n for nodes in RS_LAYER_NODES.values() for n in nodes)

RS_PART_TO_NODE: dict[str, str] = {
    "extrusion-40120-1100": "bottom_frame",
    "extrusion-40160-500": "bottom_frame",
    "extrusion-4080-830": "bottom_frame",
    "extrusion-40160-930": "upper_frame",
    "extrusion-4080-1220": "upper_frame",
    "corner-bracket": "corner_brackets",
    "sliding-plate": "sliding_plates",
    "omni-pod": "omni_pod",
    "pivot-bridge": "pivot_bridge",
    "amc-controller": "electronics",
    "servo-driver": "electronics",
    "power-unit": "electronics",
}


def _rs_viewer_node(inst) -> str:
    """GLB node for one RS assembly instance (same split as rs-ultimate)."""
    name = inst.name
    key = inst.part_key
    if key == "slick-tire":
        return f"slick_tire_{CORNER_KEYS[name.removeprefix('slick-tire-')]}"
    if key == "suspension-puck":
        return f"suspension_puck_{CORNER_KEYS[name.removeprefix('suspension-puck-')]}"
    if name.startswith("vertical-actuator-"):
        if name.endswith("-body"):
            corner = name[len("vertical-actuator-"):-len("-body")]
            return f"vertical_actuator_body_{CORNER_KEYS[corner]}"
        corner = name[len("vertical-actuator-"):-len("-rod")]
        return f"vertical_actuator_rod_{CORNER_KEYS[corner]}"
    if name.startswith("tl-actuator-rear-"):
        return "tl_actuator_rear_body" if name.endswith("-body") else "tl_actuator_rear_rod"
    if name.startswith("tl-actuator-front-"):
        return "tl_actuator_front_body" if name.endswith("-body") else "tl_actuator_front_rod"
    if name.startswith("surge-actuator-"):
        return "surge_actuator_body" if name.endswith("-body") else "surge_actuator_rod"
    if key in ("tl-clevis", "surge-clevis"):
        return "actuator_upper_mounts"
    if key in ("tl-saddle", "surge-riser"):
        return "actuator_lower_mounts"
    return RS_PART_TO_NODE[key]


RIG_NODE_ORDER = (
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
    "seat_rails",
    "seat_sliders",
)
MONITOR_NODE_ORDER = (
    "monitor_shells",
    "monitor_screens",
    "monitor_accents",
    "top_monitor_shells",
    "top_monitor_screens",
    "top_monitor_accents",
)
SIDECAR_NODE_ORDER = tuple(SIDECAR_NODES)
NODE_ORDER = (
    RIG_NODE_ORDER
    + MONITOR_NODE_ORDER
    + RS_NODE_ORDER
    + ("subwoofer",)
    + SIDECAR_NODE_ORDER
)

#: Instance names grouped into the rig CAD viewer nodes.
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
    "plexi_panels": (),  # every instance whose name starts with "plexi-"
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
    "seat_rails": ("seat_rails_black", (0.060, 0.063, 0.068), 0.70, 0.42),
    "seat_sliders": ("seat_slider_black_steel", (0.040, 0.042, 0.046), 0.60, 0.45),
    "monitor_shells": ("lg27gp83b_shell_black_plastic", (0.040, 0.042, 0.048), 0.10, 0.52),
    "monitor_screens": ("lg27gp83b_screen_glass", (0.018, 0.050, 0.085), 0.00, 0.18),
    "monitor_accents": ("lg27gp83b_accent_red", (0.520, 0.030, 0.030), 0.00, 0.35),
    "top_monitor_shells": ("lg27gp83b_shell_black_plastic", (0.040, 0.042, 0.048), 0.10, 0.52),
    "top_monitor_screens": ("lg27gp83b_screen_glass", (0.018, 0.050, 0.085), 0.00, 0.18),
    "top_monitor_accents": ("lg27gp83b_accent_red", (0.520, 0.030, 0.030), 0.00, 0.35),
    "subwoofer": ("rsl_10s_mkii_black", (0.040, 0.040, 0.044), 0.08, 0.55),
    "sidecar_frame": ("aluminium_1530_raw_silver", (0.720, 0.740, 0.770), 0.88, 0.32),
    "rack_plate": ("aluminium_plate_raw_silver", (0.700, 0.720, 0.750), 0.88, 0.34),
    "shelf_rails": ("shelf_angle_raw_silver", (0.640, 0.660, 0.690), 0.88, 0.36),
    "sidecar_plexi": ("plexiglass_clear_3mm", (0.540, 0.780, 0.860), 0.0, 0.08),
    "slide_rails": ("aluminium_angle_raw_silver", (0.640, 0.660, 0.690), 0.88, 0.36),
    "torrent_body": ("torrent_charcoal", (0.050, 0.055, 0.065), 0.45, 0.50),
    "torrent_glass": ("torrent_tempered_glass", (0.030, 0.045, 0.065), 0.0, 0.06),
}

# RS ULTIMATE finish: red on black (mirrors rs-ultimate @ 2b93f1d).
_RS_MATERIALS: dict[str, tuple[str, tuple[float, float, float], float, float]] = {
    "bottom_frame": ("frame_black_anodized", (0.040, 0.042, 0.047), 0.78, 0.42),
    "upper_frame": ("upper_black_anodized", (0.048, 0.050, 0.056), 0.78, 0.42),
    "corner_brackets": ("bracket_red_anodized", (0.72, 0.075, 0.055), 0.72, 0.38),
    "sliding_plates": ("plate_silver_anodized", (0.62, 0.64, 0.67), 0.80, 0.34),
    "slick_tires": ("slick_tire_polymer", (0.018, 0.018, 0.020), 0.05, 0.72),
    "suspension_pucks": ("puck_red_anodized", (0.68, 0.075, 0.060), 0.70, 0.36),
    "omni_pod": ("omni_pod_red", (0.42, 0.060, 0.050), 0.62, 0.40),
    "pivot_bridge": ("bridge_black", (0.040, 0.042, 0.047), 0.75, 0.42),
    "vertical_actuator_bodies": ("actuator_red_black", (0.26, 0.045, 0.040), 0.62, 0.40),
    "vertical_actuator_rods": ("actuator_rod_steel", (0.58, 0.60, 0.64), 0.86, 0.28),
    "tl_actuator_rear_body": ("actuator_red_black", (0.26, 0.045, 0.040), 0.62, 0.40),
    "tl_actuator_rear_rod": ("actuator_rod_steel", (0.58, 0.60, 0.64), 0.86, 0.28),
    "tl_actuator_front_body": ("actuator_red_black", (0.26, 0.045, 0.040), 0.62, 0.40),
    "tl_actuator_front_rod": ("actuator_rod_steel", (0.58, 0.60, 0.64), 0.86, 0.28),
    "surge_actuator_body": ("actuator_red_black", (0.26, 0.045, 0.040), 0.62, 0.40),
    "surge_actuator_rod": ("actuator_rod_steel", (0.58, 0.60, 0.64), 0.86, 0.28),
    "actuator_upper_mounts": ("mounts_black", (0.045, 0.047, 0.052), 0.70, 0.42),
    "actuator_lower_mounts": ("mounts_black", (0.045, 0.047, 0.052), 0.70, 0.42),
}
for _layer, _nodes in RS_LAYER_NODES.items():
    for _node in _nodes:
        MATERIALS[_node] = _RS_MATERIALS[_layer]

#: Nodes whose materials use alpha blending.
MATERIAL_ALPHA: dict[str, float] = {
    "sidecar_plexi": 0.32,
    "torrent_glass": 0.38,
}


def _node_shapes():
    """World-placed shapes for every viewer node (X across, Y to pedal end, Z up)."""
    out: dict[str, list] = {}
    instances = build_instances(VARIANTS["standard"])
    by_name = {inst.name: inst.body for inst in instances}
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

    # Seat-area hardware ported from tk-racing-pro @ 03fd3ae (viewer-only, rides with rig).
    out["seat_rails"] = [build_seat_rails(include_handle=False)]
    out["seat_sliders"] = [build_seat_sliders(), build_seat_pull_handle()]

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

    # Fourth LG 27GP83B-B flipped upside down, bottom edge anchored to the centre
    # monitor's top front edge and pitched 27.6 deg down at the convergence point.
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

    # eRacing-Lab RS ULTIMATE Gen 2 mounted under the rig (vendored rs_ultimate @
    # 2b93f1d, offset (290, 725, -300)), split exactly like the rs-ultimate viewer.
    for node in RS_NODE_ORDER:
        out[node] = []
    rs_offset = Location(tuple(float(v) for v in TK_RACING_PRO_OFFSET_MM))
    for inst in build_rs_instances(RS, include_electronics=False, validate=True):
        node = _rs_viewer_node(inst)
        if node == "electronics" or node not in out:
            raise KeyError(f"unexpected RS viewer node {node!r} for {inst.name!r}")
        out[node].append(inst.body.moved(rs_offset))

    # RSL Speedwoofer 10S MKII on the floor front-right of the motion platform.
    out["subwoofer"] = subwoofer_parts(VARIANTS["standard"])

    # Sim-Rig-Sidecar on the floor to the left, 10 mm clear of the swept rig envelope.
    sidecar = sidecar_nodes()
    for node in SIDECAR_NODES:
        out[node] = sidecar[node]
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
        tol = 0.9 if node_name in SIDECAR_NODES else linear_mm
        ang = 0.7 if node_name in SIDECAR_NODES else angular
        pos, nrm = _tessellate(node_shapes[node_name], tol, ang)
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
            alpha = MATERIAL_ALPHA.get(node_name)
            material = Material(
                name=mat_name,
                pbrMetallicRoughness=PbrMetallicRoughness(
                    baseColorFactor=[rgb[0], rgb[1], rgb[2], 1.0 if alpha is None else alpha],
                    metallicFactor=metallic,
                    roughnessFactor=roughness,
                ),
                doubleSided=True,
            )
            if alpha is not None:
                material.alphaMode = "BLEND"
            g.materials.append(material)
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
    parser.add_argument("--angular", type=float, default=0.55, help="angular tessellation tolerance (rad)")
    args = parser.parse_args()
    write_glb(MODELS / "sim-rig.glb", args.linear, args.angular)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
