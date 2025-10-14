"""
Python wrapper for BAMG mesh remeshing library.

This module provides a high-level interface to the BAMG remeshing functionality
using NumPy arrays for input and output.
"""

import numpy as np
from typing import Dict, Tuple, Union

try:
    # Import the compiled Cython extension
    from remesher_cython import py_init_and_remesh, py_init_and_remesh_2d
    _EXTENSION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Cython extension not available: {e}")
    print("Please build the extension using: python setup.py build_ext --inplace")
    _EXTENSION_AVAILABLE = False


class BamgRemesher:
    """
    High-level interface to BAMG mesh remeshing functionality.
    """
    
    def __init__(self):
        if not _EXTENSION_AVAILABLE:
            raise ImportError("Cython extension is not available. Please build it first.")
    
    def remesh(self, 
               triangles: np.ndarray, 
               x_coords: np.ndarray, 
               y_coords: np.ndarray) -> Dict[str, Union[np.ndarray, int]]:
        """
        Perform mesh remeshing using BAMG.
        
        Parameters:
        -----------
        triangles : numpy.ndarray
            Triangle connectivity. Can be:
            - 1D array of shape (N*3,) with flattened triangle indices
            - 2D array of shape (N, 3) with triangle vertex indices
        x_coords : numpy.ndarray (shape=(M,))
            X coordinates of mesh vertices
        y_coords : numpy.ndarray (shape=(M,))
            Y coordinates of mesh vertices  
        
        Returns:
        --------
        dict : Dictionary containing remeshed data
            'triangles': numpy array of triangle connectivity
            'x_coords': numpy array of X coordinates  
            'y_coords': numpy array of Y coordinates
            'num_elements': number of triangles
            'num_nodes': number of vertices
        
        Examples:
        ---------
        >>> import numpy as np
        >>> remesher = BamgRemesher()
        
        # Using 2D triangle array
        >>> triangles = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)
        >>> x = np.array([0.0, 1.0, 0.0, 1.0])
        >>> y = np.array([0.0, 0.0, 1.0, 1.0])
        >>> result = remesher.remesh(triangles, x, y)
        
        """
        
        # Validate inputs
        triangles = np.asarray(triangles, dtype=np.int32)
        x_coords = np.asarray(x_coords, dtype=np.float64)
        y_coords = np.asarray(y_coords, dtype=np.float64)
        
        if x_coords.shape != y_coords.shape:
            raise ValueError("x_coords and y_coords must have the same shape")
        
        if x_coords.ndim != 1:
            raise ValueError("x_coords and y_coords must be 1D arrays")
        
        # Handle different triangle array formats
        return py_init_and_remesh_2d(triangles, x_coords, y_coords)
    
