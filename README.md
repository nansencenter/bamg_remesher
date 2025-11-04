# BAMG Remesher Python Extension

This package provides a Python interface to the BAMG (Bidimensional Anisotropic Mesh Generator) library for mesh remeshing using Cython and NumPy arrays.

## Features

- **NumPy Integration**: Direct support for NumPy arrays as input and output
- **Flexible Input**: Accepts both 1D (flattened) and 2D triangle connectivity arrays
- **File I/O**: Load from and save to text files compatible with the original C++ interface
- **High Performance**: Cython wrapper provides minimal overhead over direct C++ calls
- **Easy to Use**: High-level Python API with comprehensive error checking

## Installation

### Prerequisites

1. **Build the BAMG library** (if not already built):
   ```bash
   make -C bamg
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Build the Extension**

```bash
python setup.py build_ext --inplace
```

4. **Install the Package**
```bash
python setup.py install
```


## Usage

### Quick Start

```python
import numpy as np
from bamg_remesher import BamgRemesher, BamgOpts

# Create input mesh data
x0 = np.array([0.0, 1.0, 0.0, 1.0], dtype=np.float64)
y0 = np.array([0.0, 0.0, 1.0, 1.0], dtype=np.float64)
t0 = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)

# Perform remeshing
x1, y1, t1 = remesh_arrays(x0 y0, t0)

# Define options for coarser remeshing
opts = BamgOpts(hmin=0.1, hmax=0.2)
x2, y2, t2 = remesher.remesh(x0 y0, t0, opts)
```

## Testing

Run the comprehensive test suite:
```bash
pytest test_remesher.py -v
```

## License

This extension follows the same license as the original BAMG library.