"""Unit tests for the equation builder."""

import pytest

from vectorvisualizer.domain import DimensionMode, reset_color_index
from vectorvisualizer.equations import generate_equation_vectors


class TestGenerate2D:
    def setup_method(self):
        reset_color_index()

    def test_produces_three_vectors(self):
        vecs = generate_equation_vectors(
            [[1, 2], [3, 4]], [5, 6], DimensionMode.TWO_D,
        )
        assert len(vecs) == 3

    def test_column_labels(self):
        vecs = generate_equation_vectors(
            [[1, 2], [3, 4]], [5, 6], DimensionMode.TWO_D,
        )
        labels = [v.label for v in vecs]
        assert labels == ["X column", "Y column", "Result"]

    def test_column_values_transposed(self):
        vecs = generate_equation_vectors(
            [[1, 2], [3, 4]], [5, 6], DimensionMode.TWO_D,
        )
        # X column = first column of matrix = (row0[0], row1[0], 0)
        assert vecs[0].values == pytest.approx((1.0, 3.0, 0.0))
        # Y column = second column = (row0[1], row1[1], 0)
        assert vecs[1].values == pytest.approx((2.0, 4.0, 0.0))

    def test_result_values(self):
        vecs = generate_equation_vectors(
            [[1, 2], [3, 4]], [5, 6], DimensionMode.TWO_D,
        )
        assert vecs[2].values == pytest.approx((5.0, 6.0, 0.0))

    def test_z_is_zero_in_2d(self):
        vecs = generate_equation_vectors(
            [[1, 2], [3, 4]], [5, 6], DimensionMode.TWO_D,
        )
        for v in vecs:
            assert v.values[2] == 0.0


class TestGenerate3D:
    def setup_method(self):
        reset_color_index()

    def test_produces_four_vectors(self):
        vecs = generate_equation_vectors(
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
            [10, 11, 12],
            DimensionMode.THREE_D,
        )
        assert len(vecs) == 4

    def test_column_labels_3d(self):
        vecs = generate_equation_vectors(
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
            [10, 11, 12],
            DimensionMode.THREE_D,
        )
        labels = [v.label for v in vecs]
        assert labels == ["X column", "Y column", "Z column", "Result"]

    def test_z_column_values(self):
        vecs = generate_equation_vectors(
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
            [10, 11, 12],
            DimensionMode.THREE_D,
        )
        # Z column = third column = (row0[2], row1[2], row2[2])
        assert vecs[2].values == pytest.approx((3.0, 6.0, 9.0))
