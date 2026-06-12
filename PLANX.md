# Vector Space Visualizer Desktop App

## Summary
Build a Python 3.11 desktop app using `PySide6`, `pyqtgraph`, and `numpy`. The app opens in 2D mode by default, supports a one-switch 3D mode, renders all vectors from origin, allows free camera rotation in both modes, and keeps code split into small domain, UI, rendering, and animation modules.

## Key Design
- Use `PySide6==6.11.1` for the native desktop shell and `pyqtgraph==0.14.0` for OpenGL 3D rendering; both support the installed Python 3.11 environment. Sources: [PySide6 PyPI](https://pypi.org/project/PySide6/), [pyqtgraph PyPI](https://pypi.org/project/pyqtgraph/), [GLViewWidget docs](https://pyqtgraph.readthedocs.io/en/latest/api_reference/3dgraphics/glviewwidget.html).
- Store every vector as `values=(x,y,z)`, `coefficients=(cx,cy,cz)`, `label`, `color`, and optional `animation`.
- Rendered endpoint equals component-wise multiplication: `(x*cx, y*cy, z*cz)`.
- In 2D mode, `z` inputs are disabled and rendered as `0`, but stored `z` values are preserved when switching back to 3D.
- Vector list supports edit values, edit coefficients, edit label, play/reset animation, and delete.
- Equation builder creates editable snapshots: Generate/Regenerate adds a fresh set of 4 vectors: `X column`, `Y column`, `Z column`, and `Result`. Old generated vectors remain until deleted.
- 2D equations use two rows and store vectors as `(row1,row2,0)`. 3D equations use three rows.

## Implementation Steps And Commits
- Commit 1, `chore: initialize desktop vector visualizer project`: initialize Git, add `pyproject.toml`, `.gitignore`, package skeleton, README, and pytest setup.
- Commit 2, `feat: add vector domain model`: add dataclasses, vector math, dimension behavior, color generation, and unit tests.
- Commit 3, `feat: render interactive vector space`: add OpenGL viewport, axes/grid, vector arrows, labels, camera controls, and 2D/3D scene switching.
- Commit 4, `feat: add vector creation and editable list`: add main window layout, vector form, list editor, label/color display, coefficient editing, and delete button.
- Commit 5, `feat: add coefficient animations`: add per-vector animation settings, play/reset, play all, interpolation timer, and animation tests.
- Commit 6, `feat: add equation builder snapshots`: add equation input panel, column-format preview, generate/regenerate snapshot vectors, and equation-generation tests.
- Commit 7, `docs: document usage and acceptance checks`: add run instructions and manual verification checklist.

## Test Plan
- Unit tests for endpoint calculation, 2D `z` preservation, color uniqueness, equation column generation, animation interpolation, reset behavior, and play-all no-op behavior for non-animated vectors.
- Manual checks: create/edit/delete vectors, switch 2D/3D, confirm disabled `z` is preserved, rotate camera in 2D, generate equation vectors, regenerate snapshots, play/reset one vector, and play all.

## Assumptions
- No equation solving is included in v1; this is visualization only.
- Vectors are not persisted between app restarts in v1.
- Animation changes coefficients only, not the raw vector values.
- Generated equation vectors are normal editable snapshot vectors after creation.
