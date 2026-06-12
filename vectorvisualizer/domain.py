"""Vector domain model: dataclasses, math helpers, dimension behavior, color generation."""

from __future__ import annotations

import colorsys
import dataclasses
import enum
import math
from typing import Optional


class DimensionMode(enum.Enum):
    """Whether the scene is in 2D or 3D mode."""

    TWO_D = "2D"
    THREE_D = "3D"


@dataclasses.dataclass
class AnimationSettings:
    """Per-vector animation configuration.

    ``start`` and ``end`` are coefficient triples.  During playback the
    coefficients are linearly interpolated from *start* to *end* over
    ``duration_ms`` milliseconds.
    """

    start: tuple[float, float, float] = (1.0, 1.0, 1.0)
    end: tuple[float, float, float] = (1.0, 1.0, 1.0)
    duration_ms: int = 1000
    loop: bool = False


@dataclasses.dataclass
class VectorData:
    """A single vector stored by the application.

    * ``values`` – the raw (x, y, z) components.
    * ``coefficients`` – multiplied component-wise with *values* to produce the
      rendered endpoint: ``(x*cx, y*cy, z*cz)``.
    * ``label`` – user-visible name.
    * ``color`` – ``(r, g, b)`` floats in 0‑1 range.
    * ``animation`` – optional per-vector animation settings.
    """

    values: tuple[float, float, float] = (0.0, 0.0, 0.0)
    coefficients: tuple[float, float, float] = (1.0, 1.0, 1.0)
    label: str = ""
    color: tuple[float, float, float] = (1.0, 1.0, 1.0)
    animation: Optional[AnimationSettings] = None


# ---------------------------------------------------------------------------
# Vector math
# ---------------------------------------------------------------------------

def rendered_endpoint(vec: VectorData, mode: DimensionMode) -> tuple[float, float, float]:
    """Return the rendered endpoint of *vec* given the current dimension mode.

    The endpoint is ``(vx*cx, vy*cy, vz*cz)``.  In 2D mode the z component
    of the result is forced to zero (the stored z values are preserved).
    """
    vx, vy, vz = vec.values
    cx, cy, cz = vec.coefficients
    x = vx * cx
    y = vy * cy
    z = vz * cz
    if mode is DimensionMode.TWO_D:
        z = 0.0
    return (x, y, z)


def vector_length(endpoint: tuple[float, float, float]) -> float:
    """Return the Euclidean length of *endpoint*."""
    return math.sqrt(sum(c * c for c in endpoint))


# ---------------------------------------------------------------------------
# Dimension behavior helpers
# ---------------------------------------------------------------------------

def apply_dimension_mode(vec: VectorData, mode: DimensionMode) -> VectorData:
    """Return a *copy* of *vec* with z handling according to *mode*.

    In 2D mode the z component of ``values`` and ``coefficients`` is
    **preserved** in the stored data — only the rendering path forces z to 0.
    This is a no-op convenience; the enforcement happens at render time.
    """
    return dataclasses.replace(vec)  # identity copy; z stored unchanged


# ---------------------------------------------------------------------------
# Color generation
# ---------------------------------------------------------------------------

_color_index: int = 0
# Golden-angle spacing for hue to maximise perceptual distance between
# sequentially generated colors.
_GOLDEN_ANGLE = 137.508


def next_color() -> tuple[float, float, float]:
    """Return the next unique-ish color as ``(r, g, b)`` floats in 0‑1."""
    global _color_index
    hue = (_color_index * _GOLDEN_ANGLE) % 360.0
    _color_index += 1
    r, g, b = colorsys.hls_to_rgb(hue / 360.0, 0.55, 0.85)
    return (round(r, 4), round(g, 4), round(b, 4))


def reset_color_index() -> None:
    """Reset the colour counter (mainly for tests)."""
    global _color_index
    _color_index = 0
