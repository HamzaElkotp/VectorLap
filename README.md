# Vector Space Visualizer (VectorLap)

Interactive 2D/3D vector space visualizer built with PySide6 and pyqtgraph.

## Quick Start

```bash
# Create a virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows

# Install dependencies
pip install -e ".[dev]"

# Run the application
python -m vectorvisualizer.app
```

## Features

- **2D/3D Mode Toggle** — switch between 2D and 3D visualization with a single button
- **Vector Management** — create, edit, and delete vectors with custom labels and auto-assigned colors
- **Coefficient Editing** — modify vector coefficients in the list; rendered endpoint = `(vx*cx, vy*cy, vz*cz)`
- **Coefficient Animations** — per-vector start/end coefficients, duration, loop; play individual or all
- **Equation Builder** — enter a matrix and result vector; generate editable X/Y/Z column + Result vectors
- **Free Camera Rotation** — drag to rotate/zoom in both 2D and 3D modes

## Running Tests

```bash
pytest
```

## Manual Verification Checklist

- [ ] Launch the app; viewport opens in **2D mode** (top-down view)
- [ ] Add a vector; it appears as an arrow from the origin in the viewport
- [ ] Edit `label`, `vx/vy/vz`, `cx/cy/cz` inline in the table; arrow updates live
- [ ] Delete a vector via the ✕ button; arrow disappears
- [ ] Click **Switch to 3D**; z-inputs enable, camera tilts to 3D perspective
- [ ] While in 2D, confirm the z spin-box is disabled; the stored z is preserved when returning to 3D
- [ ] Drag in the viewport to rotate the camera (both modes)
- [ ] Add a vector with **Animate** checked, set end coefficients, click **▶ Play All**; the arrow animates
- [ ] Click **■ Stop All**; animation halts and coefficients freeze
- [ ] In the Equation Builder, enter matrix values and click **Generate / Regenerate**; X column, Y column (Z column in 3D), and Result vectors appear in the list
- [ ] Click **Generate / Regenerate** again; a new set of snapshot vectors is added without removing the old ones
