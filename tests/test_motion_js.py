# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the sim-rig adaptation of rs-ultimate's 6-DOF motion driver."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MOTION_JS = ROOT / "tools" / "motion.js"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node is required to exercise tools/motion.js")


def _run(js: str):
    result = subprocess.run(
        [NODE, "-e", js],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return json.loads(result.stdout)


def _apply(m, p):
    return [
        m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12],
        m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13],
        m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14],
    ]


@pytest.fixture(scope="module")
def motion():
    """Evaluated motion matrices in the sim-rig glTF frame (metres, Y up)."""
    js = r"""
const M = require('./tools/motion.js');
const mat = (g, v) => { const m = M.matrix(g, v); return m ? Array.from(m) : null; };
const out = {
  rig0: mat('rig', {}),
  rigHeave: mat('rig', {heave: 75}),
  rigRoll: mat('rig', {roll: 10}),
  rigSway: mat('rig', {sway: 50}),
  upperSurge: mat('upper', {surge: 50}),
  frontLeftX: mat('upper_corner_rl', {spanX: 826}),
  frontRightX: mat('upper_corner_rr', {spanX: 826}),
  rearLeftX: mat('upper_corner_fl', {spanX: 826}),
  frontRightY: mat('rig_corner_rr', {frontY: 1410}),
  frontLeftYBody: mat('rig_corner_rl', {frontY: 1100}),
  rearLeftY: mat('rig_corner_fl', {frontY: 1410}),
  rearRodY: mat('rod_fl', {frontY: 1410}),
  frontRodY: mat('rod_rr', {frontY: 1410}),
  unknown: mat('sidecar_frame', {}),
  ids: M.ids,
  spanIds: M.spanIds,
  limits: M.limits({spanX: 826, frontY: 1100}),
  limitsLong: M.limits({spanX: 752, frontY: 1410}),
  constrained: M.constrain({heave: 500, pitch: 30, roll: 30, surge: 500, sway: 500, yaw: 90}),
  constrainedFront: M.constrain({frontY: 1410, pitch: 8}),
};
console.log(JSON.stringify(out));
"""
    return _run(js)


def test_neutral_pose_is_identity_and_static_groups_are_null(motion) -> None:
    assert motion["unknown"] is None
    ident = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    for i, v in enumerate(ident):
        assert motion["rig0"][i] == pytest.approx(v, abs=1e-6)
    assert motion["ids"] == ["heave", "pitch", "roll", "surge", "sway", "yaw"]
    assert motion["spanIds"] == ["spanX", "frontY"]


def test_rig_motion_uses_the_shifted_rs_mount_origin(motion) -> None:
    # Heave is a pure vertical translation in the sim-rig glTF frame.
    assert motion["rigHeave"][12:15] == pytest.approx([0.0, 0.075, 0.0], abs=1e-6)
    # Sway +50 is a pure +X translation.
    assert motion["rigSway"][12:15] == pytest.approx([0.05, 0.0, 0.0], abs=1e-6)
    # Surge +50 moves rearward in RS terms = +0.05 m rig Y = -0.05 m glTF Z.
    assert motion["upperSurge"][12:15] == pytest.approx([0.0, 0.0, -0.05], abs=1e-6)
    # Roll about the RS foot-plane pivot at rig (290, 550, -100) -> glTF (0.290, -0.100, -0.550).
    pivot_gltf = [0.290, -0.100, -0.550]
    assert _apply(motion["rigRoll"], pivot_gltf) == pytest.approx(pivot_gltf, abs=1e-5)
    above = [0.290, 0.0, -0.550]
    moved = _apply(motion["rigRoll"], above)
    assert moved[0] == pytest.approx(0.30736, abs=1e-4)
    assert moved[1] == pytest.approx(-0.00152, abs=1e-4)
    assert moved[2] == pytest.approx(-0.550, abs=1e-6)


def test_rear_actuators_fixed_and_front_pair_sliders_move_only_the_front(motion) -> None:
    # Rear pair (fl/fr nodes = local sy -1, rig Y 40) never moves with either mounting slider.
    for key in ("rearLeftX", "rearLeftY", "rearRodY"):
        assert motion[key][12:15] == pytest.approx([0.0, 0.0, 0.0], abs=1e-6)
    # Front pair (rr/rl nodes = rig front, default Y 1060): spanX 752 -> 826 moves
    # left/right front corners -37 / +37 mm in rig X.
    assert motion["frontLeftX"][12] == pytest.approx(-0.037, abs=2e-4)
    assert motion["frontRightX"][12] == pytest.approx(+0.037, abs=2e-4)
    # frontY 1410 moves the front pair +350 mm rig Y = -0.350 m glTF Z (pose zero).
    assert motion["frontRightY"][12:15] == pytest.approx([0.0, 0.0, -0.350], abs=2e-4)
    assert motion["frontLeftYBody"][12:15] == pytest.approx([0.0, 0.0, -0.040], abs=2e-4)
    assert motion["frontRodY"][12:15] == pytest.approx([0.0, 0.0, -0.350], abs=2e-4)


def test_limits_and_constraints_hold_against_extreme_inputs(motion) -> None:
    lim = motion["limits"]
    assert lim["pitch"]["max"] == pytest.approx(7.8)  # frontY 1100, front arm 550
    assert lim["roll"]["max"] == pytest.approx(10.4)  # at spanX 826
    assert set(lim) == {"heave", "pitch", "roll", "surge", "sway", "yaw", "spanX", "frontY"}
    lim_long = motion["limitsLong"]
    assert lim_long["pitch"]["max"] == pytest.approx(4.95)  # frontY 1410, front arm 860
    c = motion["constrained"]
    assert -75.0 <= c["heave"] <= 75.0
    assert -50.0 <= c["surge"] <= 50.0
    assert -50.0 <= c["sway"] <= 50.0
    assert -10.0 <= c["yaw"] <= 10.0
    assert c["spanX"] == 752.0 and c["frontY"] == 1060.0
    cf = motion["constrainedFront"]
    assert cf["frontY"] == 1410.0
    assert abs(cf["pitch"]) <= 4.95 + 1e-9
