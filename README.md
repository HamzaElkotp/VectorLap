# Vector Space Visualizer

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

- **2D/3D Mode Toggle** — switch between 2D and 3D visualization with a single toggle
- **Vector Management** — create, edit, and delete vectors with custom labels and colors
- **Coefficient Editing** — modify vector coefficients; rendered endpoint = component-wise product
- **Coefficient Animations** — animate coefficients with play/reset controls
- **Equation Builder** — generate column/result vectors from matrix equations
- **Free Camera Rotation** — rotate/zoom the viewport in both 2D and 3D modes

## Running Tests

```bash
pytest
```
