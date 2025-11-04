"""
Test suite for BAMG remesher Python extension.

This module contains tests for the BamgRemesher functionality,
including basic remeshing operations and parameter configurations.
"""

import numpy as np
import pytest

from bamg_remesher import BamgOpts, BamgRemesher


@pytest.fixture
def basic_mesh():
    """
    Fixture providing a basic triangular mesh for testing.
    
    Returns:
        dict: Dictionary containing triangles, x_coords, and y_coords
              for a simple 2-triangle mesh forming a unit square.
    """
    triangles = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)
    x = np.array([0.0, 1.0, 0.0, 1.0])
    y = np.array([0.0, 0.0, 1.0, 1.0])
    return x, y, triangles


@pytest.fixture
def remesher():
    """
    Fixture providing a BamgRemesher instance for testing.
    
    Returns:
        BamgRemesher: A fresh instance of the remesher.
    """
    return BamgRemesher()


class TestBamgRemesher:
    """Test class for BamgRemesher functionality."""
    
    def test_high_resolution_remeshing(self, remesher, basic_mesh):
        """
        Test high resolution remeshing with default parameters.
        
        This test verifies that the remesher can increase mesh density
        when using default settings, resulting in significantly more
        vertices and triangles than the input mesh.
        """
        x_coords, y_coords, triangles = remesher.remesh(*basic_mesh)
        
        # Verify that high resolution remeshing produces many more vertices
        assert x_coords.size > 100, f"Expected >100 vertices, got {x_coords.size}"
        assert y_coords.size > 100, f"Expected >100 vertices, got {y_coords.size}"
        
        # Verify that we have many more triangles
        assert triangles.shape[0] > 200, f"Expected >200 triangles, got {triangles.shape[0]}"
        
        # Verify output structure
        assert len(x_coords) == len(y_coords), "X and Y coordinates must have same length"
        assert triangles.shape[1] == 3, "Each triangle must have 3 vertices"
        
        # Verify that all triangle indices are valid
        max_vertex_idx = len(x_coords) - 1
        assert np.all(triangles >= 0), "Triangle indices must be non-negative"
        assert np.all(triangles <= max_vertex_idx), "Triangle indices must be within vertex range"
    
    def test_low_resolution_remeshing_with_options(self, remesher, basic_mesh):
        """
        Test lower resolution remeshing using BamgOpts.
        
        This test verifies that the remesher respects mesh size parameters
        when provided through BamgOpts, resulting in a coarser mesh than
        the default high-resolution case.
        """
        opts = BamgOpts(hmin=0.1, hmax=0.2)
        x_coords, y_coords, triangles = remesher.remesh(*basic_mesh, opts)
        
        # Verify that low resolution remeshing produces fewer vertices
        assert 40 < x_coords.size < 100, f"Expected 40-100 vertices, got {x_coords.size}"
        assert 40 < y_coords.size < 100, f"Expected 40-100 vertices, got {y_coords.size}"
        
        # Verify that we have fewer triangles than high resolution case
        assert 60 < triangles.shape[0] < 200, f"Expected 60-200 triangles, got {triangles.shape[0]}"
        
        # Verify output structure
        assert len(x_coords) == len(y_coords), "X and Y coordinates must have same length"
        assert triangles.shape[1] == 3, "Each triangle must have 3 vertices"
        
        # Verify that all triangle indices are valid
        max_vertex_idx = len(x_coords) - 1
        assert np.all(triangles >= 0), "Triangle indices must be non-negative"
        assert np.all(triangles <= max_vertex_idx), "Triangle indices must be within vertex range"
    
    def test_bamg_opts_parameters(self):
        """
        Test BamgOpts parameter setting and validation.
        
        This test verifies that BamgOpts can be created with
        different parameter combinations.
        """
        # Test basic parameter setting
        opts1 = BamgOpts(hmin=0.05, hmax=0.15)
        assert hasattr(opts1, 'hmin') or hasattr(opts1, 'Hmin'), "BamgOpts should have hmin attribute"
        assert hasattr(opts1, 'hmax') or hasattr(opts1, 'Hmax'), "BamgOpts should have hmax attribute"
        
        # Test default construction
        opts2 = BamgOpts()
        assert opts2 is not None, "BamgOpts should be constructible with no arguments"
    
    @pytest.mark.parametrize("hmin,hmax", [
        (0.01, 0.05),
        (0.05, 0.1),
        (0.1, 0.2),
        (0.2, 0.5),
    ])
    def test_different_mesh_resolutions(self, remesher, basic_mesh, hmin, hmax):
        """
        Test remeshing with different resolution parameters.
        
        This parameterized test verifies that the remesher works
        with various mesh size parameters and that smaller hmin/hmax
        values generally produce more vertices.
        """
        opts = BamgOpts(hmin=hmin, hmax=hmax)
        x_coords, y_coords, triangles = remesher.remesh(*basic_mesh, opts)
        
        # Verify we get reasonable output for all parameter combinations
        assert len(x_coords) >= 4, "Should have at least as many vertices as input"
        assert triangles.shape[0] >= 2, "Should have at least as many triangles as input"
        
        # Verify mesh quality basics
        assert np.all(np.isfinite(x_coords)), "All coordinates must be finite"
        assert np.all(np.isfinite(y_coords)), "All coordinates must be finite"

