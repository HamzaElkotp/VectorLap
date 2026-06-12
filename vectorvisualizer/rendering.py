"""OpenGL viewport: axes, grid, vector arrows, labels, camera, 2D/3D switching."""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np
import pyqtgraph.opengl as gl

from vectorvisualizer.domain import DimensionMode, VectorData, rendered_endpoint

if TYPE_CHECKING:
    from collections.abc import Sequence


class VectorScene:
    """Manages the 3D scene: the ``GLViewWidget`` plus all drawn items."""

    def __init__(self) -> None:
        self.widget = gl.GLViewWidget()
        self.widget.setBackgroundColor((18, 18, 24, 255))
        self.widget.setCameraPosition(distance=14, elevation=25, azimuth=45)

        self._mode: DimensionMode = DimensionMode.TWO_D
        self._vector_items: dict[int, list[gl.GLLinePlotItem]] = {}
        # id(VectorData) -> list of GL items belonging to that vector

        self._build_static_scene()

    # ------------------------------------------------------------------
    # Static scene furniture
    # ------------------------------------------------------------------

    def _build_static_scene(self) -> None:
        self._grid = gl.GLGridItem()
        self._grid.setSize(20, 20)
        self._grid.setSpacing(1, 1)
        self._grid.setColor((255, 255, 255, 25))
        self.widget.addItem(self._grid)

        self._axes_items: list[gl.GLLinePlotItem] = []
        self._build_axes()

    def _build_axes(self) -> None:
        # Remove old axes
        for item in self._axes_items:
            self.widget.removeItem(item)
        self._axes_items.clear()

        axis_len = 10.0
        axes_data = [
            # positions,            color
            (np.array([[0, 0, 0], [axis_len, 0, 0]], dtype=np.float32), (1.0, 0.3, 0.3, 0.9)),   # X red
            (np.array([[0, 0, 0], [0, axis_len, 0]], dtype=np.float32), (0.3, 1.0, 0.3, 0.9)),   # Y green
        ]
        if self._mode is DimensionMode.THREE_D:
            axes_data.append(
                (np.array([[0, 0, 0], [0, 0, axis_len]], dtype=np.float32), (0.3, 0.5, 1.0, 0.9))  # Z blue
            )
        for pos, color in axes_data:
            line = gl.GLLinePlotItem(pos=pos, color=color, width=2.0, antialias=True)
            self.widget.addItem(line)
            self._axes_items.append(line)

    # ------------------------------------------------------------------
    # Dimension mode
    # ------------------------------------------------------------------

    @property
    def mode(self) -> DimensionMode:
        return self._mode

    def set_mode(self, mode: DimensionMode) -> None:
        self._mode = mode
        self._build_axes()
        if mode is DimensionMode.TWO_D:
            self.widget.setCameraPosition(elevation=90, azimuth=0)
            self._grid.setSize(20, 20)
        else:
            self.widget.setCameraPosition(elevation=25, azimuth=45)
            self._grid.setSize(20, 20)

    # ------------------------------------------------------------------
    # Vector drawing
    # ------------------------------------------------------------------

    def draw_vectors(self, vectors: Sequence[VectorData]) -> None:
        """Clear and re-draw all vectors."""
        self._clear_vector_items()
        for vec in vectors:
            self._draw_one(vec)

    def _clear_vector_items(self) -> None:
        for items in self._vector_items.values():
            for item in items:
                self.widget.removeItem(item)
        self._vector_items.clear()

    def _draw_one(self, vec: VectorData) -> None:
        ep = rendered_endpoint(vec, self._mode)
        origin = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        end = np.array(ep, dtype=np.float32)
        color = (*vec.color, 1.0)

        items: list[gl.GLLinePlotItem] = []

        # Main shaft
        shaft = gl.GLLinePlotItem(
            pos=np.array([origin, end], dtype=np.float32),
            color=color,
            width=2.5,
            antialias=True,
        )
        self.widget.addItem(shaft)
        items.append(shaft)

        # Arrowhead (small lines from tip)
        length = float(np.linalg.norm(end - origin))
        if length > 0.01:
            direction = (end - origin) / length
            head_size = min(0.35, length * 0.2)

            # Build two perpendicular vectors for the arrowhead
            if abs(direction[0]) < 0.9:
                perp = np.cross(direction, np.array([1, 0, 0], dtype=np.float32))
            else:
                perp = np.cross(direction, np.array([0, 1, 0], dtype=np.float32))
            perp = perp / (np.linalg.norm(perp) + 1e-9)

            perp2 = np.cross(direction, perp)
            perp2 = perp2 / (np.linalg.norm(perp2) + 1e-9)

            base = end - direction * head_size
            for p in [perp, -perp, perp2, -perp2]:
                wing_tip = base + p * head_size * 0.4
                wing = gl.GLLinePlotItem(
                    pos=np.array([end, wing_tip], dtype=np.float32),
                    color=color,
                    width=2.0,
                    antialias=True,
                )
                self.widget.addItem(wing)
                items.append(wing)

        # Label (rendered as a small scatter-point with text — pyqtgraph
        # GLTextItem is available since 0.13)
        try:
            txt = gl.GLTextItem(
                pos=end + np.array([0.15, 0.15, 0.15], dtype=np.float32),
                text=vec.label or "",
                color=(*[int(c * 255) for c in vec.color], 220),
            )
            self.widget.addItem(txt)
            items.append(txt)  # type: ignore[arg-type]
        except Exception:
            pass  # GLTextItem may be unavailable on some builds

        self._vector_items[id(vec)] = items
