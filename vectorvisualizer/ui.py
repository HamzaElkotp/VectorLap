"""Main window, vector form, list editor, equation panel — all PySide6 UI."""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from vectorvisualizer.animation import AnimationController
from vectorvisualizer.domain import (
    AnimationSettings,
    DimensionMode,
    VectorData,
    next_color,
    rendered_endpoint,
)
from vectorvisualizer.equations import generate_equation_vectors
from vectorvisualizer.rendering import VectorScene

# ---------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------

DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #121218;
    color: #d4d4dc;
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}
QGroupBox {
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    margin-top: 14px;
    padding: 14px 10px 10px 10px;
    font-weight: 600;
    color: #a0a0c0;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
}
QLineEdit, QDoubleSpinBox {
    background: #1e1e2a;
    border: 1px solid #2a2a3a;
    border-radius: 5px;
    padding: 5px 8px;
    color: #e0e0f0;
    selection-background-color: #4a6fa5;
}
QLineEdit:focus, QDoubleSpinBox:focus {
    border-color: #5b7fc7;
}
QPushButton {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #3a3a5c, stop:1 #2e2e48);
    border: 1px solid #3a3a5c;
    border-radius: 6px;
    padding: 6px 16px;
    color: #d0d0e8;
    font-weight: 600;
}
QPushButton:hover {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #4e4e72, stop:1 #3e3e60);
    border-color: #5b7fc7;
}
QPushButton:pressed {
    background: #2a2a44;
}
QPushButton#btnAdd {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #2d6a4f, stop:1 #1b4332);
    border-color: #2d6a4f;
}
QPushButton#btnAdd:hover {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #40916c, stop:1 #2d6a4f);
}
QPushButton#btnDelete {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #6a2d2d, stop:1 #4a1b1b);
    border-color: #6a2d2d;
}
QPushButton#btnDelete:hover {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #913f3f, stop:1 #6a2d2d);
}
QPushButton#btnPlayAll {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #4a6fa5, stop:1 #364f7a);
    border-color: #4a6fa5;
}
QPushButton#btnGenerate {
    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
        stop:0 #7b5ea7, stop:1 #5a3d82);
    border-color: #7b5ea7;
}
QTableWidget {
    background: #16161e;
    border: 1px solid #2a2a3a;
    border-radius: 6px;
    gridline-color: #22222e;
    selection-background-color: #2a3a5a;
}
QTableWidget::item {
    padding: 4px;
}
QHeaderView::section {
    background: #1c1c28;
    border: none;
    border-bottom: 1px solid #2a2a3a;
    padding: 6px;
    color: #8888aa;
    font-weight: 600;
}
QCheckBox {
    spacing: 6px;
    color: #b0b0cc;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #3a3a5c;
    background: #1e1e2a;
}
QCheckBox::indicator:checked {
    background: #4a6fa5;
    border-color: #5b7fc7;
}
QLabel#sectionTitle {
    font-size: 11px;
    font-weight: 700;
    color: #6a6a8a;
    text-transform: uppercase;
    letter-spacing: 1px;
}
"""


class MainWindow(QMainWindow):
    """Top-level application window."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Vector Space Visualizer")
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(DARK_STYLE)

        self._vectors: list[VectorData] = []
        self._scene = VectorScene()
        self._anim = AnimationController(self._vectors, on_update=self._refresh_scene)

        self._build_ui()
        self._refresh_scene()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter)

        # Left panel — controls
        left = QWidget()
        left.setMaximumWidth(420)
        left.setMinimumWidth(320)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(12, 12, 6, 12)
        left_layout.setSpacing(8)

        left_layout.addWidget(self._build_mode_toggle())
        left_layout.addWidget(self._build_vector_form())
        left_layout.addWidget(self._build_vector_table())
        left_layout.addWidget(self._build_animation_controls())
        left_layout.addWidget(self._build_equation_panel())
        left_layout.addStretch()

        splitter.addWidget(left)

        # Right panel — 3D viewport
        vp = QWidget()
        vp_layout = QVBoxLayout(vp)
        vp_layout.setContentsMargins(0, 0, 0, 0)
        vp_layout.addWidget(self._scene.widget)
        splitter.addWidget(vp)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

    # -- Mode toggle --

    def _build_mode_toggle(self) -> QWidget:
        group = QGroupBox("Dimension Mode")
        layout = QHBoxLayout(group)

        self._mode_label = QLabel("2D")
        self._mode_label.setStyleSheet("font-size:18px; font-weight:700; color:#7baaf7;")
        layout.addWidget(self._mode_label)

        self._btn_toggle = QPushButton("Switch to 3D")
        self._btn_toggle.clicked.connect(self._toggle_mode)
        layout.addWidget(self._btn_toggle)
        return group

    def _toggle_mode(self) -> None:
        if self._scene.mode is DimensionMode.TWO_D:
            new = DimensionMode.THREE_D
            self._btn_toggle.setText("Switch to 2D")
            self._mode_label.setText("3D")
        else:
            new = DimensionMode.TWO_D
            self._btn_toggle.setText("Switch to 3D")
            self._mode_label.setText("2D")
        self._scene.set_mode(new)
        self._update_z_enabled()
        self._update_equation_rows()
        self._refresh_scene()

    # -- Vector creation form --

    def _build_vector_form(self) -> QWidget:
        group = QGroupBox("Add Vector")
        layout = QVBoxLayout(group)

        # Label
        row_label = QHBoxLayout()
        row_label.addWidget(QLabel("Label"))
        self._inp_label = QLineEdit()
        self._inp_label.setPlaceholderText("e.g. v1")
        row_label.addWidget(self._inp_label)
        layout.addLayout(row_label)

        # Values
        row_vals = QHBoxLayout()
        row_vals.addWidget(QLabel("Values"))
        self._inp_vx = self._spin(-99, 99, 1.0)
        self._inp_vy = self._spin(-99, 99, 1.0)
        self._inp_vz = self._spin(-99, 99, 0.0)
        row_vals.addWidget(QLabel("x")); row_vals.addWidget(self._inp_vx)
        row_vals.addWidget(QLabel("y")); row_vals.addWidget(self._inp_vy)
        row_vals.addWidget(QLabel("z")); row_vals.addWidget(self._inp_vz)
        layout.addLayout(row_vals)

        # Coefficients
        row_coeff = QHBoxLayout()
        row_coeff.addWidget(QLabel("Coeff"))
        self._inp_cx = self._spin(-99, 99, 1.0)
        self._inp_cy = self._spin(-99, 99, 1.0)
        self._inp_cz = self._spin(-99, 99, 1.0)
        row_coeff.addWidget(QLabel("cx")); row_coeff.addWidget(self._inp_cx)
        row_coeff.addWidget(QLabel("cy")); row_coeff.addWidget(self._inp_cy)
        row_coeff.addWidget(QLabel("cz")); row_coeff.addWidget(self._inp_cz)
        layout.addLayout(row_coeff)

        # Animation row
        row_anim = QHBoxLayout()
        self._chk_anim = QCheckBox("Animate")
        row_anim.addWidget(self._chk_anim)
        row_anim.addWidget(QLabel("End cx"))
        self._inp_ecx = self._spin(-99, 99, 1.0)
        row_anim.addWidget(self._inp_ecx)
        row_anim.addWidget(QLabel("cy"))
        self._inp_ecy = self._spin(-99, 99, 1.0)
        row_anim.addWidget(self._inp_ecy)
        row_anim.addWidget(QLabel("cz"))
        self._inp_ecz = self._spin(-99, 99, 1.0)
        row_anim.addWidget(self._inp_ecz)
        layout.addLayout(row_anim)

        # Duration + loop
        row_dur = QHBoxLayout()
        row_dur.addWidget(QLabel("Duration ms"))
        self._inp_dur = self._spin(100, 30000, 1000)
        self._inp_dur.setDecimals(0)
        row_dur.addWidget(self._inp_dur)
        self._chk_loop = QCheckBox("Loop")
        row_dur.addWidget(self._chk_loop)
        layout.addLayout(row_dur)

        btn_add = QPushButton("Add Vector")
        btn_add.setObjectName("btnAdd")
        btn_add.clicked.connect(self._add_vector)
        layout.addWidget(btn_add)

        self._update_z_enabled()
        return group

    # -- Vector table --

    def _build_vector_table(self) -> QWidget:
        group = QGroupBox("Vectors")
        layout = QVBoxLayout(group)

        self._table = QTableWidget(0, 8)
        self._table.setHorizontalHeaderLabels(
            ["Label", "vx", "vy", "vz", "cx", "cy", "cz", ""]
        )
        header = self._table.horizontalHeader()
        for i in range(7):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        self._table.verticalHeader().setVisible(False)
        self._table.cellChanged.connect(self._on_cell_changed)
        layout.addWidget(self._table)

        return group

    # -- Animation controls --

    def _build_animation_controls(self) -> QWidget:
        group = QGroupBox("Animation")
        layout = QHBoxLayout(group)
        btn_play_all = QPushButton("▶  Play All")
        btn_play_all.setObjectName("btnPlayAll")
        btn_play_all.clicked.connect(self._play_all)
        layout.addWidget(btn_play_all)

        btn_stop = QPushButton("■  Stop All")
        btn_stop.clicked.connect(self._stop_all)
        layout.addWidget(btn_stop)
        return group

    # -- Equation builder --

    def _build_equation_panel(self) -> QWidget:
        group = QGroupBox("Equation Builder")
        self._eq_layout = QVBoxLayout(group)

        desc = QLabel("Enter matrix rows and result vector:")
        desc.setStyleSheet("color:#8888aa; font-size:11px;")
        self._eq_layout.addWidget(desc)

        self._eq_rows_container = QVBoxLayout()
        self._eq_row_spins: list[list[QDoubleSpinBox]] = []
        self._eq_layout.addLayout(self._eq_rows_container)

        # Result row
        res_row = QHBoxLayout()
        res_row.addWidget(QLabel("Result"))
        self._eq_result_spins: list[QDoubleSpinBox] = []
        self._eq_res_layout = res_row
        self._eq_layout.addLayout(res_row)

        self._update_equation_rows()

        btn_gen = QPushButton("Generate / Regenerate")
        btn_gen.setObjectName("btnGenerate")
        btn_gen.clicked.connect(self._generate_equation)
        self._eq_layout.addWidget(btn_gen)
        return group

    def _update_equation_rows(self) -> None:
        """Rebuild matrix input rows based on current dimension mode."""
        # Clear existing
        for spins in self._eq_row_spins:
            for s in spins:
                s.deleteLater()
        self._eq_row_spins.clear()

        # Remove old row layouts (but keep container)
        while self._eq_rows_container.count():
            item = self._eq_rows_container.takeAt(0)
            if item.layout():
                while item.layout().count():
                    child = item.layout().takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()

        n = 2 if self._scene.mode is DimensionMode.TWO_D else 3
        for r in range(n):
            row_layout = QHBoxLayout()
            row_layout.addWidget(QLabel(f"Row {r+1}"))
            spins: list[QDoubleSpinBox] = []
            for _ in range(n):
                s = self._spin(-99, 99, 0.0)
                row_layout.addWidget(s)
                spins.append(s)
            self._eq_row_spins.append(spins)
            self._eq_rows_container.addLayout(row_layout)

        # Rebuild result spins
        for s in self._eq_result_spins:
            s.deleteLater()
        self._eq_result_spins.clear()
        # Remove old result spins from layout (keep label)
        while self._eq_res_layout.count() > 1:
            item = self._eq_res_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()
        for _ in range(n):
            s = self._spin(-99, 99, 0.0)
            self._eq_res_layout.addWidget(s)
            self._eq_result_spins.append(s)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _add_vector(self) -> None:
        label = self._inp_label.text().strip() or f"v{len(self._vectors) + 1}"
        vals = (self._inp_vx.value(), self._inp_vy.value(), self._inp_vz.value())
        coeffs = (self._inp_cx.value(), self._inp_cy.value(), self._inp_cz.value())

        anim: Optional[AnimationSettings] = None
        if self._chk_anim.isChecked():
            anim = AnimationSettings(
                start=coeffs,
                end=(self._inp_ecx.value(), self._inp_ecy.value(), self._inp_ecz.value()),
                duration_ms=int(self._inp_dur.value()),
                loop=self._chk_loop.isChecked(),
            )

        vec = VectorData(
            values=vals,
            coefficients=coeffs,
            label=label,
            color=next_color(),
            animation=anim,
        )
        self._vectors.append(vec)
        self._rebuild_table()
        self._refresh_scene()

    def _rebuild_table(self) -> None:
        self._table.blockSignals(True)
        self._table.setRowCount(len(self._vectors))
        for i, vec in enumerate(self._vectors):
            ep = rendered_endpoint(vec, self._scene.mode)
            r, g, b = vec.color
            color = QColor(int(r * 255), int(g * 255), int(b * 255))

            label_item = QTableWidgetItem(vec.label)
            label_item.setForeground(color)
            font = QFont()
            font.setBold(True)
            label_item.setFont(font)
            self._table.setItem(i, 0, label_item)

            for j, val in enumerate(vec.values):
                it = QTableWidgetItem(f"{val:.2f}")
                it.setForeground(color)
                self._table.setItem(i, 1 + j, it)

            for j, val in enumerate(vec.coefficients):
                it = QTableWidgetItem(f"{val:.2f}")
                it.setForeground(color)
                self._table.setItem(i, 4 + j, it)

            btn_del = QPushButton("✕")
            btn_del.setObjectName("btnDelete")
            btn_del.setFixedSize(28, 28)
            btn_del.clicked.connect(lambda _, idx=i: self._delete_vector(idx))
            self._table.setCellWidget(i, 7, btn_del)

        self._table.blockSignals(False)

    def _on_cell_changed(self, row: int, col: int) -> None:
        if row >= len(self._vectors):
            return
        vec = self._vectors[row]
        item = self._table.item(row, col)
        if item is None:
            return
        text = item.text()
        try:
            if col == 0:
                vec.label = text
            elif 1 <= col <= 3:
                vals = list(vec.values)
                vals[col - 1] = float(text)
                vec.values = tuple(vals)  # type: ignore[assignment]
            elif 4 <= col <= 6:
                coeffs = list(vec.coefficients)
                coeffs[col - 4] = float(text)
                vec.coefficients = tuple(coeffs)  # type: ignore[assignment]
        except ValueError:
            pass
        self._refresh_scene()

    def _delete_vector(self, idx: int) -> None:
        if 0 <= idx < len(self._vectors):
            self._vectors.pop(idx)
            self._rebuild_table()
            self._refresh_scene()

    def _play_all(self) -> None:
        self._anim.play_all()

    def _stop_all(self) -> None:
        self._anim.stop_all()
        self._refresh_scene()

    def _generate_equation(self) -> None:
        matrix_rows: list[list[float]] = []
        for row_spins in self._eq_row_spins:
            matrix_rows.append([s.value() for s in row_spins])
        result_vals = [s.value() for s in self._eq_result_spins]
        new_vecs = generate_equation_vectors(matrix_rows, result_vals, self._scene.mode)
        self._vectors.extend(new_vecs)
        self._rebuild_table()
        self._refresh_scene()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _update_z_enabled(self) -> None:
        enabled = self._scene.mode is DimensionMode.THREE_D
        self._inp_vz.setEnabled(enabled)
        self._inp_cz.setEnabled(enabled)
        self._inp_ecz.setEnabled(enabled)
        if not enabled:
            self._inp_vz.setValue(0.0)

    def _refresh_scene(self) -> None:
        self._scene.draw_vectors(self._vectors)

    @staticmethod
    def _spin(lo: float, hi: float, default: float) -> QDoubleSpinBox:
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setValue(default)
        s.setDecimals(2)
        s.setSingleStep(0.5)
        return s
