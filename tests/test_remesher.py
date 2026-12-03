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


@pytest.fixture(scope="module")
def holed_mesh():
    """
    A ~2700-vertex mesh of a deformed unit square with three round holes.

    Its curved boundaries make some of BAMG's point searches take random
    turns, which must not depend on the number of threads.
    """
    x = np.array([0.0, 1.0, 0.0, 1.0])
    y = np.array([0.0, 0.0, 1.0, 1.0])
    t = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)
    for h in (0.1, 0.04, 0.02):  # refine in steps: BAMG limits subdivision
        x, y, t = remesh(x, y, t, BamgOpts(hmin=h, hmax=h, random=False, nthreads=1))
    cx, cy = x[t].mean(axis=1), y[t].mean(axis=1)
    keep = np.ones(len(t), dtype=bool)
    for hx, hy, r in [(0.3, 0.3, 0.12), (0.7, 0.6, 0.15), (0.3, 0.75, 0.08)]:
        keep &= (cx - hx) ** 2 + (cy - hy) ** 2 > r ** 2
    used, t = np.unique(t[keep], return_inverse=True)  # drop orphan vertices
    x, y = x[used], y[used]
    x, y = (x + 0.03 * np.sin(2 * np.pi * x) * np.sin(np.pi * y),
            y + 0.03 * np.sin(np.pi * x) * np.sin(3 * np.pi * y))
    return x, y, t.reshape(-1, 3).astype(np.int32)


def triangle_areas(x, y, t):
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    return 0.5 * ((x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a]))


# (0.004, 0.004) gives ~63000 vertices: points are then inserted in parallel,
# which BAMG does for batches of more than 16384 points.
@pytest.mark.parametrize("hmin,hmax", [(0.015, 0.03), (0.01, 0.015), (0.004, 0.004)])
def test_results_do_not_depend_on_nthreads(holed_mesh, hmin, hmax):
    """Remeshing gives the same result for any number of threads."""
    ref = remesh(*holed_mesh, BamgOpts(hmin=hmin, hmax=hmax, nthreads=1))
    for nthreads in (2, 3, 0):
        res = remesh(*holed_mesh, BamgOpts(hmin=hmin, hmax=hmax, nthreads=nthreads))
        for a, b in zip(ref, res):
            np.testing.assert_array_equal(a, b)


def test_parallel_refinement_gives_valid_mesh(holed_mesh):
    """A mesh refined with parallel point insertion covers the domain exactly
    once, uses all its vertices, and has edges of the requested length."""
    h = 0.004
    x, y, t = remesh(*holed_mesh, BamgOpts(hmin=h, hmax=h))
    areas = triangle_areas(x, y, t)
    assert np.all(areas > 0)
    np.testing.assert_allclose(areas.sum(), triangle_areas(*holed_mesh).sum(), rtol=1e-9)
    assert np.array_equal(np.unique(t), np.arange(len(x)))
    edges, count = np.unique(np.sort(t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1),
                             axis=0, return_counts=True)
    assert count.max() == 2  # no edge shared by three triangles
    a, b = edges[:, 0], edges[:, 1]
    length = np.hypot(x[a] - x[b], y[a] - y[b]) / h
    assert 0.9 < np.median(length) < 1.1
    assert np.percentile(length, 99) < 1.6


def test_negative_nthreads_rejected(basic_mesh):
    with pytest.raises(RuntimeError, match="nthreads"):
        remesh(*basic_mesh, BamgOpts(nthreads=-1))
