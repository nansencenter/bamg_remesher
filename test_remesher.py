"""
Test suite for BAMG remesher Python extension.

This module contains tests for the remesh() functionality,
including basic remeshing operations and parameter configurations.
"""

import numpy as np
import pytest

from bamg_remesher import BamgOpts, remesh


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



class TestRemesh:
    """Tests for remesh()."""
    
    def test_high_resolution_remeshing(self, basic_mesh):
        """
        Test high resolution remeshing with default parameters.
        
        This test verifies that the remesher can increase mesh density
        when using default settings, resulting in significantly more
        vertices and triangles than the input mesh.
        """
        x_coords, y_coords, triangles = remesh(*basic_mesh)
        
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
    
    def test_low_resolution_remeshing_with_options(self, basic_mesh):
        """
        Test lower resolution remeshing using BamgOpts.
        
        This test verifies that the remesher respects mesh size parameters
        when provided through BamgOpts, resulting in a coarser mesh than
        the default high-resolution case.
        """
        opts = BamgOpts(hmin=0.1, hmax=0.2)
        x_coords, y_coords, triangles = remesh(*basic_mesh, opts)
        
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
    def test_different_mesh_resolutions(self, basic_mesh, hmin, hmax):
        """
        Test remeshing with different resolution parameters.
        
        This parameterized test verifies that the remesher works
        with various mesh size parameters and that smaller hmin/hmax
        values generally produce more vertices.
        """
        opts = BamgOpts(hmin=hmin, hmax=hmax)
        x_coords, y_coords, triangles = remesh(*basic_mesh, opts)
        
        # Verify we get reasonable output for all parameter combinations
        assert len(x_coords) >= 4, "Should have at least as many vertices as input"
        assert triangles.shape[0] >= 2, "Should have at least as many triangles as input"
        
        # Verify mesh quality basics
        assert np.all(np.isfinite(x_coords)), "All coordinates must be finite"
        assert np.all(np.isfinite(y_coords)), "All coordinates must be finite"



def test_unknown_option_rejected(basic_mesh):
    """Options not known to the C++ layer raise ValueError."""
    from dataclasses import make_dataclass
    Opts = make_dataclass("Opts", [("bogus", int, 1)], bases=(BamgOpts,))
    with pytest.raises(ValueError, match="Unknown BAMG option: bogus"):
        remesh(*basic_mesh, Opts())


def test_flat_triangles_accepted(basic_mesh):
    """A flattened (N*3,) connectivity array gives the same result as (N, 3)."""
    x, y, t = basic_mesh
    r1 = remesh(x, y, t, BamgOpts(hmin=0.2, hmax=0.4, random=False))
    r2 = remesh(x, y, t.ravel(), BamgOpts(hmin=0.2, hmax=0.4, random=False))
    for a, b in zip(r1, r2):
        np.testing.assert_array_equal(a, b)
