"""Per-vector coefficient animation with play/reset and play-all support."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Optional

from PySide6.QtCore import QTimer

from vectorvisualizer.domain import AnimationSettings, VectorData

if TYPE_CHECKING:
    pass


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def interpolate_coefficients(
    settings: AnimationSettings,
    t: float,
) -> tuple[float, float, float]:
    """Return interpolated coefficients at normalized time *t* (0‑1)."""
    t = max(0.0, min(1.0, t))
    return (
        _lerp(settings.start[0], settings.end[0], t),
        _lerp(settings.start[1], settings.end[1], t),
        _lerp(settings.start[2], settings.end[2], t),
    )


class AnimationController:
    """Drives coefficient animations for a list of vectors.

    Call ``play(index)`` to start animating one vector's coefficients,
    ``reset(index)`` to snap back, or ``play_all()`` to animate every
    vector that has an ``AnimationSettings`` attached.
    """

    TICK_MS = 16  # ~60 fps

    def __init__(
        self,
        vectors: list[VectorData],
        on_update: Optional[Callable[[], None]] = None,
    ) -> None:
        self._vectors = vectors
        self._on_update = on_update

        # Mapping vector-list-index -> elapsed ms
        self._active: dict[int, float] = {}
        self._timer = QTimer()
        self._timer.setInterval(self.TICK_MS)
        self._timer.timeout.connect(self._tick)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def play(self, index: int) -> None:
        """Start (or restart) animation for the vector at *index*."""
        vec = self._vectors[index]
        if vec.animation is None:
            return
        vec.coefficients = vec.animation.start
        self._active[index] = 0.0
        if not self._timer.isActive():
            self._timer.start()

    def reset(self, index: int) -> None:
        """Snap vector at *index* back to its animation start coefficients."""
        vec = self._vectors[index]
        if vec.animation is None:
            return
        self._active.pop(index, None)
        vec.coefficients = vec.animation.start
        if not self._active and self._timer.isActive():
            self._timer.stop()
        if self._on_update:
            self._on_update()

    def play_all(self) -> None:
        """Animate every vector that has animation settings; skip the rest."""
        for i, vec in enumerate(self._vectors):
            if vec.animation is not None:
                self.play(i)

    def stop_all(self) -> None:
        """Stop all running animations."""
        self._active.clear()
        if self._timer.isActive():
            self._timer.stop()

    # ------------------------------------------------------------------
    # Internal tick
    # ------------------------------------------------------------------

    def _tick(self) -> None:
        finished: list[int] = []
        for idx, elapsed in list(self._active.items()):
            vec = self._vectors[idx]
            anim = vec.animation
            if anim is None:
                finished.append(idx)
                continue

            elapsed += self.TICK_MS
            t = elapsed / anim.duration_ms if anim.duration_ms > 0 else 1.0

            if t >= 1.0:
                if anim.loop:
                    elapsed = 0.0
                    t = 0.0
                else:
                    t = 1.0
                    finished.append(idx)

            vec.coefficients = interpolate_coefficients(anim, t)
            self._active[idx] = elapsed

        for idx in finished:
            self._active.pop(idx, None)

        if not self._active and self._timer.isActive():
            self._timer.stop()

        if self._on_update:
            self._on_update()
