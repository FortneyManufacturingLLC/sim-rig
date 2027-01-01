# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Small first-party build123d helpers shared by the geometry modules.

The model frame is +X right (seen from the front), +Y rearward and +Z up.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import (
    Align,
    Box,
    Circle,
    Cylinder,
    Location,
    Polyline,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    Sketch,
    extrude,
    make_face,
)
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location


@dataclass(frozen=True)
class AssemblyInstance:
    """One placed body of an assembly, grouped for export and the viewer."""

    name: str
    part_key: str
    group: str
    body: object


#: Local sketch (u, v) -> world (X, Z); local +z -> world -Y.
XZ_TO_NEG_Y = ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))
#: Local sketch (u, v) -> world (Y, Z); local +z -> world +X.
YZ_TO_X = ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
#: Identity: local (u, v) -> world (X, Y); local +z -> world +Z.
XY_TO_Z = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def place(shape, origin, ex, ey, ez):
    """Move ``shape`` by the rigid frame (origin, ex, ey, ez)."""
    trsf = gp_Trsf()
    trsf.SetValues(
        ex[0], ey[0], ez[0], origin[0],
        ex[1], ey[1], ez[1], origin[1],
        ex[2], ey[2], ez[2], origin[2],
    )
    return shape.moved(Location(TopLoc_Location(trsf)))


def moved_sketch(shape, cx: float, cy: float):
    return Pos(cx, cy) * shape


def rrect(x0: float, x1: float, y0: float, y1: float, radius: float = 0.0) -> Sketch:
    """Rounded rectangle in a 2-D sketch plane, given corner extents."""
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    r = max(0.0, min(radius, w / 2.0 - 1e-6, h / 2.0 - 1e-6))
    shape = RectangleRounded(w, h, r) if r > 0 else Rectangle(w, h)
    return moved_sketch(shape, cx, cy)


def circle(cx: float, cy: float, diameter: float) -> Sketch:
    return Pos(cx, cy) * Circle(diameter / 2.0)


def slab(face, plane: tuple, origin: tuple[float, float, float], thickness: float):
    """Extrude a 2-D face along the plane's local +z from ``origin``."""
    return place(extrude(face, amount=thickness), origin, *plane)


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
    """Axis-aligned box from corner extents."""
    return Pos((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl_y(x: float, z: float, diameter: float, y0: float, y1: float):
    """Cylinder whose axis runs along +Y from ``y0`` to ``y1``."""
    length = y1 - y0
    return Pos(x, (y0 + y1) / 2.0, z) * Rot(-90, 0, 0) * Cylinder(diameter / 2.0, length)


def cyl_z(x: float, y: float, diameter: float, z0: float, z1: float):
    """Cylinder whose axis runs along +Z from ``z0`` to ``z1``."""
    return Pos(x, y, (z0 + z1) / 2.0) * Cylinder(diameter / 2.0, z1 - z0)


def cyl_x(x0: float, x1: float, y: float, z: float, diameter: float):
    """Cylinder whose axis runs along +X from ``x0`` to ``x1``."""
    return Pos((x0 + x1) / 2.0, y, z) * Rot(0, 90, 0) * Cylinder(diameter / 2.0, x1 - x0)


def ring_y(x: float, z: float, od: float, id_: float, y0: float, y1: float):
    """Annular ring with its axis along +Y."""
    return cyl_y(x, z, od, y0, y1) - cyl_y(x, z, id_, y0 - 0.5, y1 + 0.5)


def rounded_slab_y(
    x0: float, x1: float, z0: float, z1: float, radius: float, y0: float, y1: float
):
    """Rounded rectangle in the XZ plane, extruded along Y from ``y0`` to ``y1``."""
    face = rrect(x0, x1, z0, z1, radius)
    return slab(face, XZ_TO_NEG_Y, (0.0, y1, 0.0), y1 - y0)


def round_slab_y(x: float, z: float, diameter: float, y0: float, y1: float):
    """Circular plate in the XZ plane, extruded along Y from ``y0`` to ``y1``."""
    face = circle(0.0, 0.0, diameter)
    return slab(face, XZ_TO_NEG_Y, (x, y1, z), y1 - y0)


def prism_xz(points: list[tuple[float, float]], y0: float, y1: float):
    """Extrude a closed XZ polygon along Y from ``y0`` to ``y1``."""
    face = make_face(Polyline(*points, close=True))
    return slab(face, XZ_TO_NEG_Y, (0.0, y1, 0.0), y1 - y0)


def prism_xy(points: list[tuple[float, float]], z0: float, z1: float):
    """Extrude a closed XY polygon along Z from ``z0`` to ``z1``."""
    face = make_face(Polyline(*points, close=True))
    return place(extrude(face, amount=z1 - z0), (0.0, 0.0, z0), *XY_TO_Z)


def try_fillet(shape, edges, radius: float):
    """Fillet selected edges, returning the unfilleted shape if OCCT refuses."""
    if radius <= 0 or not edges:
        return shape
    try:
        from build123d import fillet

        return fillet(edges, radius)
    except Exception:
        return shape


def edges_near(shape, axis: str, value: float, tol: float = 1e-3):
    from build123d import Axis

    ax = {"x": Axis.X, "y": Axis.Y, "z": Axis.Z}[axis]
    return shape.edges().filter_by_position(ax, value - tol, value + tol)


__all__ = [
    "AssemblyInstance",
    "XY_TO_Z",
    "XZ_TO_NEG_Y",
    "YZ_TO_X",
    "box",
    "circle",
    "cyl_x",
    "cyl_y",
    "cyl_z",
    "edges_near",
    "moved_sketch",
    "place",
    "prism_xy",
    "prism_xz",
    "ring_y",
    "round_slab_y",
    "rounded_slab_y",
    "rrect",
    "slab",
    "try_fillet",
]
