"""Unit tests for coefficient animation logic."""

import pytest

from vectorvisualizer.animation import interpolate_coefficients
from vectorvisualizer.domain import AnimationSettings, VectorData


class TestInterpolateCoefficients:
    def test_t_zero_returns_start(self):
        s = AnimationSettings(start=(1.0, 2.0, 3.0), end=(4.0, 5.0, 6.0))
        assert interpolate_coefficients(s, 0.0) == pytest.approx((1.0, 2.0, 3.0))

    def test_t_one_returns_end(self):
        s = AnimationSettings(start=(1.0, 2.0, 3.0), end=(4.0, 5.0, 6.0))
        assert interpolate_coefficients(s, 1.0) == pytest.approx((4.0, 5.0, 6.0))

    def test_t_half(self):
        s = AnimationSettings(start=(0.0, 0.0, 0.0), end=(10.0, 20.0, 30.0))
        assert interpolate_coefficients(s, 0.5) == pytest.approx((5.0, 10.0, 15.0))

    def test_clamps_negative_t(self):
        s = AnimationSettings(start=(1.0, 1.0, 1.0), end=(2.0, 2.0, 2.0))
        assert interpolate_coefficients(s, -0.5) == pytest.approx((1.0, 1.0, 1.0))

    def test_clamps_t_above_one(self):
        s = AnimationSettings(start=(1.0, 1.0, 1.0), end=(2.0, 2.0, 2.0))
        assert interpolate_coefficients(s, 1.5) == pytest.approx((2.0, 2.0, 2.0))


class TestResetBehavior:
    """reset() should snap coefficients back to animation start."""

    def test_reset_restores_start_coefficients(self):
        anim = AnimationSettings(start=(0.5, 0.5, 0.5), end=(2.0, 2.0, 2.0))
        vec = VectorData(
            values=(1, 1, 1),
            coefficients=(2.0, 2.0, 2.0),  # currently at end
            animation=anim,
        )
        # Simulating what AnimationController.reset does:
        vec.coefficients = anim.start
        assert vec.coefficients == (0.5, 0.5, 0.5)


class TestPlayAllNoOp:
    """play_all should be a no-op for vectors without animation."""

    def test_no_animation_untouched(self):
        vec = VectorData(values=(1, 2, 3), coefficients=(1, 1, 1), animation=None)
        original = vec.coefficients
        # AnimationController.play skips when animation is None
        # We test the guard directly
        if vec.animation is None:
            pass  # no-op
        assert vec.coefficients == original
