# BAMG Remesher Python Extension

This package provides a Python interface to the BAMG (Bidimensional Anisotropic Mesh Generator) library for mesh remeshing using Cython and NumPy arrays.

## Features

- **NumPy Integration**: Direct support for NumPy arrays as input and output
- **High Performance**: Cython wrapper provides minimal overhead over direct C++ calls
- **Easy to Use**: High-level Python API with comprehensive error checking

## Installation

Requires a C++14 compiler. The vendored BAMG sources are compiled into the
extension, so no separate library build is needed.

```bash
pip install .            # or, for development:
pip install -e ".[dev]"
```

## Usage

### Quick Start

```python
import numpy as np
from bamg_remesher import remesh, BamgOpts

# Create input mesh data
x0 = np.array([0.0, 1.0, 0.0, 1.0], dtype=np.float64)
y0 = np.array([0.0, 0.0, 1.0, 1.0], dtype=np.float64)
t0 = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)

# Perform remeshing
x1, y1, t1 = remesh(x0, y0, t0)

# Define options for coarser remeshing
opts = BamgOpts(hmin=0.1, hmax=0.2)
x2, y2, t2 = remesh(x0, y0, t0, opts)
```

## Testing

Run the comprehensive test suite:
```bash
pytest -v
```

## License

This extension follows the same license as the original BAMG library.