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
if [ -f "remesher_cython*.so" ] || [ -f "remesher_cython*.pyd" ]; then
    echo "✓ Cython extension built successfully"
else
    echo "✗ Cython extension build failed"
    exit 1
fi

# Run tests
echo ""
echo "Running tests..."
python test_remesher.py

echo ""
echo "Build completed successfully!"
echo ""
echo "Usage examples:"
echo "  python test_remesher.py          # Run comprehensive tests"  
echo "  python -c \"from bamg_remesher import remesh_arrays; help(remesh_arrays)\""
echo ""