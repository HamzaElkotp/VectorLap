"""Unit tests for the vector domain model."""

import pytest

from vectorvisualizer.domain import (
    AnimationSettings,
    DimensionMode,
    VectorData,
    next_color,
    rendered_endpoint,
    reset_color_index,
    vector_length,
)


class TestRenderedEndpoint:
    """Tests for ``rendered_endpoint``."""

    def test_basic_multiplication(self):
        v = VectorData(values=(2.0, 3.0, 4.0), coefficients=(0.5, 2.0, 1.0))
        ep = rendered_endpoint(v, DimensionMode.THREE_D)
        assert ep == pytest.approx((1.0, 6.0, 4.0))

    def test_2d_mode_zeroes_z(self):
        v = VectorData(values=(1.0, 2.0, 5.0), coefficients=(1.0, 1.0, 1.0))
        ep = rendered_endpoint(v, DimensionMode.TWO_D)
        assert ep[2] == 0.0
        # x and y still computed normally
        assert ep[:2] == pytest.approx((1.0, 2.0))

    def test_2d_preserves_stored_z(self):
        """The stored z value must survive a 2D render call."""
        v = VectorData(values=(1.0, 2.0, 7.0), coefficients=(1.0, 1.0, 3.0))
        _ = rendered_endpoint(v, DimensionMode.TWO_D)
        # Original data untouched
        assert v.values[2] == 7.0
        assert v.coefficients[2] == 3.0

    def test_identity_coefficients(self):
        v = VectorData(values=(3.0, 4.0, 0.0))
        ep = rendered_endpoint(v, DimensionMode.THREE_D)
        assert ep == pytest.approx((3.0, 4.0, 0.0))


class TestVectorLength:
    def test_unit_vector(self):
        assert vector_length((1.0, 0.0, 0.0)) == pytest.approx(1.0)

    def test_3d_length(self):
        assert vector_length((3.0, 4.0, 0.0)) == pytest.approx(5.0)


class TestColorGeneration:
    def setup_method(self):
        reset_color_index()

    def test_unique_consecutive_colors(self):
        colors = [next_color() for _ in range(10)]
        # All should be unique tuples
        assert len(set(colors)) == 10

    def test_color_components_in_range(self):
        for _ in range(20):
            r, g, b = next_color()
            assert 0.0 <= r <= 1.0
            assert 0.0 <= g <= 1.0
            assert 0.0 <= b <= 1.0
