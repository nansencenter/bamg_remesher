#!/bin/bash

# Build script for BAMG remesher Python extension

set -e  # Exit on any error

echo "BAMG Remesher Python Extension Build Script"
echo "==========================================="

# Check if bamg library exists
if [ ! -f "bamg/lib/libbamg.so" ] && [ ! -f "bamg/lib/libbamg.dylib" ]; then
    echo "Building BAMG library first..."
    make -C bamg clean
    make -C bamg
    echo "✓ BAMG library built successfully"
else
    echo "✓ BAMG library found"
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Build Cython extension
echo ""
echo "Building Cython extension..."
python setup.py build_ext --inplace

# Check if extension was built successfully
if ls _bamg*.so _bamg*.pyd >/dev/null 2>&1; then
    echo "✓ Cython extension built successfully"
else
    echo "✗ Cython extension build failed"
    exit 1
fi

# Run tests
echo ""
echo "Running tests..."
pytest test_remesher.py

echo ""
echo "Build completed successfully!"
echo ""
echo "Usage examples:"
echo "  pytest test_remesher.py          # Run comprehensive tests"  
echo "  python -c \"from bamg_remesher import remesh; help(remesh)\""
echo ""