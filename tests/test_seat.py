# SPDX-License-Identifier: GPL-3.0-only
"""Checks for the seat-area hardware ported from tk-racing-pro @ 03fd3ae."""
from __future__ import annotations

import pytest

from sim_rig.seat import build_seat_pull_handle, build_seat_rails, build_seat_sliders


def test_seat_rails_and_brackets_geometry() -> None:
    rails = build_seat_rails(include_handle=False)
    bb = rails.bounding_box()
    # 2 x 4040 x 500 rails at Z 120..160, X 40..80 / 500..540 + 12 corner brackets
    assert (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z) == pytest.approx(
        (6.0, 574.0, 0.0, 519.0, 120.0, 160.0), abs=0.6
    )
    assert len(rails.solids()) == 14


def test_seat_pull_handle_and_sliders_geometry() -> None:
    handle = build_seat_pull_handle()
    bb = handle.bounding_box()
    # forward-sticking 12 mm U handle on two pivot blocks
    assert (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z) == pytest.approx(
        (76.0, 504.0, 412.0, 550.0, 184.0, 220.0), abs=0.2
    )
    sliders = build_seat_sliders()
    sb = sliders.bounding_box()
    # telescoping tracks + V-shaped release bar at track level
    assert (sb.min.X, sb.max.X, sb.min.Y, sb.max.Y, sb.min.Z, sb.max.Z) == pytest.approx(
        (38.0, 542.0, 65.0, 476.5, 159.5, 182.0), abs=0.2
    )
    assert len(sliders.solids()) == 10
    # include_handle=True gives rails + brackets + handle; the viewer puts the handle in seat_sliders
    full = build_seat_rails(include_handle=True).bounding_box()
    assert (full.min.X, full.max.X, full.min.Y, full.max.Y, full.min.Z, full.max.Z) == pytest.approx(
        (6.0, 574.0, 0.0, 550.0, 120.0, 220.0), abs=0.6
    )
