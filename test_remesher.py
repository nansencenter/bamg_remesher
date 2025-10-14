#!/usr/bin/env python3
"""
Test script for BAMG remesher Python extension.

This script demonstrates how to use the Cython wrapper for BAMG remeshing
with NumPy arrays.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
import sys
import os

# Add current directory to path to import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from bamg_remesher import BamgRemesher, remesh_arrays, remesh_from_files
    print("✓ Successfully imported bamg_remesher")
except ImportError as e:
    print(f"✗ Failed to import bamg_remesher: {e}")
    print("\nTo build the extension, run:")
    print("  python setup.py build_ext --inplace")
    sys.exit(1)


def create_simple_mesh():
    """Create a simple test mesh."""
    print("\n=== Creating Simple Test Mesh ===")
    
    # Create a simple square mesh
    x_coords = np.array([0.0, 1.0, 0.0, 1.0, 0.5], dtype=np.float64)
    y_coords = np.array([0.0, 0.0, 1.0, 1.0, 0.5], dtype=np.float64)
    
    # Triangles connecting the vertices
    triangles = np.array([
        [0, 1, 4],  # Bottom triangle  
        [1, 3, 4],  # Right triangle
        [3, 2, 4],  # Top triangle
        [2, 0, 4],  # Left triangle
    ], dtype=np.int32)
    
    print(f"Input mesh: {len(x_coords)} vertices, {len(triangles)} triangles")
    print(f"X coordinates: {x_coords}")
    print(f"Y coordinates: {y_coords}")
    print(f"Triangles:\n{triangles}")
    
    return triangles, x_coords, y_coords


def test_2d_array_input():
    """Test remeshing with 2D triangle array."""
    print("\n=== Test 1: 2D Triangle Array Input ===")
    
    triangles, x_coords, y_coords = create_simple_mesh()
    
    try:
        remesher = BamgRemesher()
        result = remesher.remesh(triangles, x_coords, y_coords, return_2d=True)
        
        print("✓ Remeshing successful!")
        print(f"Output mesh: {result['num_nodes']} vertices, {result['num_elements']} triangles")
        print(f"Output triangles shape: {result['triangles'].shape}")
        print(f"Output X coords shape: {result['x_coords'].shape}")
        print(f"Output Y coords shape: {result['y_coords'].shape}")
        
        return result
        
    except Exception as e:
        print(f"✗ Remeshing failed: {e}")
        return None


def test_1d_array_input():
    """Test remeshing with 1D (flattened) triangle array."""
    print("\n=== Test 2: 1D Triangle Array Input ===")
    
    triangles_2d, x_coords, y_coords = create_simple_mesh()
    triangles_1d = triangles_2d.flatten()
    
    try:
        result = remesh_arrays(triangles_1d, x_coords, y_coords, return_2d=False)
        
        print("✓ Remeshing with 1D input successful!")
        print(f"Output mesh: {result['num_nodes']} vertices, {result['num_elements']} triangles")
        print(f"Output triangles shape: {result['triangles'].shape} (should be 1D)")
        
        return result
        
    except Exception as e:
        print(f"✗ Remeshing failed: {e}")
        return None


def test_file_io():
    """Test file-based input/output."""
    print("\n=== Test 3: File I/O ===")
    
    # First create test files if they don't exist
    if not os.path.exists("mesh0t.txt"):
        print("Creating test input files...")
        triangles, x_coords, y_coords = create_simple_mesh()
        triangles_flat = triangles.flatten()
        
        # Write test files
        with open("mesh0t.txt", "w") as f:
            f.write(f"{len(triangles_flat)}\n")
            for tri in triangles_flat:
                f.write(f"{tri}\n")
        
        with open("mesh0x.txt", "w") as f:
            f.write(f"{len(x_coords)}\n")
            for x in x_coords:
                f.write(f"{x}\n")
        
        with open("mesh0y.txt", "w") as f:
            f.write(f"{len(y_coords)}\n")
            for y in y_coords:
                f.write(f"{y}\n")
        
        print("✓ Test files created")
    
    try:
        remesher = BamgRemesher()
        result = remesher.remesh_from_file()
        
        print("✓ File-based remeshing successful!")
        
        # Save output files
        remesher.save_to_file(result, "test_mesh1t.txt", "test_mesh1x.txt", "test_mesh1y.txt")
        print("✓ Output files saved with 'test_' prefix")
        
        return result
        
    except Exception as e:
        print(f"✗ File-based remeshing failed: {e}")
        return None


def visualize_mesh(result, title="Remeshed Mesh"):
    """Visualize the mesh using matplotlib."""
    if result is None:
        print("No mesh to visualize")
        return
    
    print(f"\n=== Visualizing: {title} ===")
    
    try:
        x = result['x_coords']
        y = result['y_coords']
        triangles = result['triangles']
        
        # Ensure triangles are 2D
        if triangles.ndim == 1:
            triangles = triangles.reshape(-1, 3)
        
        # Create triangulation
        tri = Triangulation(x, y, triangles)
        
        # Plot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Plot mesh
        ax1.triplot(tri, 'b-', alpha=0.7, linewidth=0.8)
        ax1.plot(x, y, 'ro', markersize=4)
        ax1.set_title(f"{title} - Mesh")
        ax1.set_aspect('equal')
        ax1.grid(True, alpha=0.3)
        
        # Plot filled triangles  
        ax2.tripcolor(tri, np.arange(len(triangles)), alpha=0.7, cmap='viridis')
        ax2.triplot(tri, 'k-', alpha=0.3, linewidth=0.5)
        ax2.set_title(f"{title} - Colored Triangles")
        ax2.set_aspect('equal')
        
        plt.tight_layout()
        plt.savefig(f"mesh_visualization_{title.lower().replace(' ', '_')}.png", dpi=150)
        print(f"✓ Visualization saved as mesh_visualization_{title.lower().replace(' ', '_')}.png")
        
        # Show plot if in interactive mode
        if hasattr(sys, 'ps1') or not sys.stderr.isatty():
            plt.show()
        else:
            print("Run in interactive mode to see plots")
        
    except Exception as e:
        print(f"✗ Visualization failed: {e}")


def main():
    """Run all tests."""
    print("BAMG Remesher Python Extension Test")
    print("=" * 40)
    
    # Test 1: 2D array input
    result_2d = test_2d_array_input()
    if result_2d:
        visualize_mesh(result_2d, "2D Array Input")
    
    # Test 2: 1D array input  
    result_1d = test_1d_array_input()
    if result_1d:
        visualize_mesh(result_1d, "1D Array Input")
    
    # Test 3: File I/O
    result_file = test_file_io()
    if result_file:
        visualize_mesh(result_file, "File IO")
    
    print("\n=== Test Summary ===")
    tests_passed = sum([
        result_2d is not None,
        result_1d is not None, 
        result_file is not None
    ])
    
    print(f"Tests passed: {tests_passed}/3")
    
    if tests_passed == 3:
        print("✓ All tests passed! The extension is working correctly.")
    else:
        print("⚠ Some tests failed. Check the error messages above.")
    
    return tests_passed == 3


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)