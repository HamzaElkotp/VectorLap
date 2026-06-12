"""Equation builder: generate snapshot vectors from a matrix equation."""

from __future__ import annotations

from vectorvisualizer.domain import DimensionMode, VectorData, next_color


def generate_equation_vectors(
    matrix_rows: list[list[float]],
    result_values: list[float],
    mode: DimensionMode,
) -> list[VectorData]:
    """Generate column + result vectors from a matrix equation.

    Parameters
    ----------
    matrix_rows:
        For 2D: ``[[a, b], [c, d]]`` (2 rows, 2 cols).
        For 3D: ``[[a, b, c], [d, e, f], [g, h, i]]`` (3 rows, 3 cols).
    result_values:
        For 2D: ``[r1, r2]``.  For 3D: ``[r1, r2, r3]``.
    mode:
        Current dimension mode — determines how z is handled.

    Returns
    -------
    list[VectorData]
        A list of 3 (2D) or 4 (3D) vectors:
        - One per matrix column (``X column``, ``Y column``, optionally ``Z column``)
        - One ``Result`` vector.
    """
    if mode is DimensionMode.TWO_D:
        return _gen_2d(matrix_rows, result_values)
    return _gen_3d(matrix_rows, result_values)


def _gen_2d(
    rows: list[list[float]],
    result: list[float],
) -> list[VectorData]:
    # Expect 2 rows × 2 cols
    r0 = rows[0] if len(rows) > 0 else [0.0, 0.0]
    r1 = rows[1] if len(rows) > 1 else [0.0, 0.0]

    col_x = (r0[0] if len(r0) > 0 else 0.0, r1[0] if len(r1) > 0 else 0.0, 0.0)
    col_y = (r0[1] if len(r0) > 1 else 0.0, r1[1] if len(r1) > 1 else 0.0, 0.0)
    res = (
        result[0] if len(result) > 0 else 0.0,
        result[1] if len(result) > 1 else 0.0,
        0.0,
    )

    return [
        VectorData(values=col_x, label="X column", color=next_color()),
        VectorData(values=col_y, label="Y column", color=next_color()),
        VectorData(values=res, label="Result", color=next_color()),
    ]


def _gen_3d(
    rows: list[list[float]],
    result: list[float],
) -> list[VectorData]:
    # Expect 3 rows × 3 cols
    def _safe(r: list[float], idx: int) -> float:
        return r[idx] if idx < len(r) else 0.0

    r0 = rows[0] if len(rows) > 0 else [0.0, 0.0, 0.0]
    r1 = rows[1] if len(rows) > 1 else [0.0, 0.0, 0.0]
    r2 = rows[2] if len(rows) > 2 else [0.0, 0.0, 0.0]

    col_x = (_safe(r0, 0), _safe(r1, 0), _safe(r2, 0))
    col_y = (_safe(r0, 1), _safe(r1, 1), _safe(r2, 1))
    col_z = (_safe(r0, 2), _safe(r1, 2), _safe(r2, 2))
    res = (
        result[0] if len(result) > 0 else 0.0,
        result[1] if len(result) > 1 else 0.0,
        result[2] if len(result) > 2 else 0.0,
    )

    return [
        VectorData(values=col_x, label="X column", color=next_color()),
        VectorData(values=col_y, label="Y column", color=next_color()),
        VectorData(values=col_z, label="Z column", color=next_color()),
        VectorData(values=res, label="Result", color=next_color()),
    ]
