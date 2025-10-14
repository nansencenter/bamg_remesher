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
               y_coords: np.ndarray,
               return_2d: bool = True) -> Dict[str, Union[np.ndarray, int]]:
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
        return_2d : bool, default=True
            If True, return triangles as 2D array (N, 3)
            If False, return triangles as 1D flattened array
        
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
        
        # Using 1D triangle array
        >>> triangles_1d = np.array([0, 1, 2, 1, 3, 2], dtype=np.int32)
        >>> result = remesher.remesh(triangles_1d, x, y, return_2d=False)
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
        if triangles.ndim == 2:
            if triangles.shape[1] != 3:
                raise ValueError("2D triangle array must have shape (N, 3)")
            if return_2d:
                return py_init_and_remesh_2d(triangles, x_coords, y_coords)
            else:
                result = py_init_and_remesh_2d(triangles, x_coords, y_coords)
                result['triangles'] = result['triangles'].flatten()
                return result
        
        elif triangles.ndim == 1:
            if triangles.shape[0] % 3 != 0:
                raise ValueError("1D triangle array length must be divisible by 3")
            if return_2d:
                result = py_init_and_remesh(triangles, x_coords, y_coords)
                result['triangles'] = result['triangles'].reshape(-1, 3)
                return result
            else:
                return py_init_and_remesh(triangles, x_coords, y_coords)
        
        else:
            raise ValueError("triangles must be 1D or 2D array")
    
    def remesh_from_file(self, 
                         triangle_file: str = "mesh0t.txt",
                         x_file: str = "mesh0x.txt", 
                         y_file: str = "mesh0y.txt",
                         return_2d: bool = True) -> Dict[str, Union[np.ndarray, int]]:
        """
        Load mesh from text files and perform remeshing.
        
        Parameters:
        -----------
        triangle_file : str
            Path to file containing triangle connectivity
        x_file : str  
            Path to file containing X coordinates
        y_file : str
            Path to file containing Y coordinates
        return_2d : bool
            Format for triangle array output
            
        Returns:
        --------
        dict : Remeshed mesh data
        """
        
        # Load triangle data
        with open(triangle_file, 'r') as f:
            num_elements = int(f.readline())
            triangles = np.zeros(num_elements, dtype=np.int32)
            for i in range(num_elements):
                triangles[i] = int(f.readline())
        
        # Load X coordinates
        with open(x_file, 'r') as f:
            num_nodes = int(f.readline())
            x_coords = np.zeros(num_nodes, dtype=np.float64)
            for i in range(num_nodes):
                x_coords[i] = float(f.readline())
        
        # Load Y coordinates  
        with open(y_file, 'r') as f:
            num_nodes_y = int(f.readline())
            if num_nodes_y != num_nodes:
                raise ValueError("X and Y coordinate files have different number of nodes")
            y_coords = np.zeros(num_nodes, dtype=np.float64)
            for i in range(num_nodes):
                y_coords[i] = float(f.readline())
        
        return self.remesh(triangles, x_coords, y_coords, return_2d=return_2d)
    
    def save_to_file(self, 
                     result: Dict[str, Union[np.ndarray, int]],
                     triangle_file: str = "mesh1t.txt",
                     x_file: str = "mesh1x.txt",
                     y_file: str = "mesh1y.txt"):
        """
        Save remeshed data to text files.
        
        Parameters:
        -----------
        result : dict
            Output from remesh() method
        triangle_file : str
            Output file for triangle connectivity
        x_file : str
            Output file for X coordinates
        y_file : str  
            Output file for Y coordinates
        """
        
        triangles = result['triangles']
        x_coords = result['x_coords']
        y_coords = result['y_coords']
        
        # Ensure triangles are flattened for output
        if triangles.ndim == 2:
            triangles = triangles.flatten()
        
        # Write triangles
        with open(triangle_file, 'w') as f:
            f.write(f"{len(triangles)}\n")
            for tri in triangles:
                f.write(f"{tri}\n")
        
        # Write X coordinates
        with open(x_file, 'w') as f:
            f.write(f"{len(x_coords)}\n")
            for x in x_coords:
                f.write(f"{x}\n")
        
        # Write Y coordinates
        with open(y_file, 'w') as f:
            f.write(f"{len(y_coords)}\n")
            for y in y_coords:
                f.write(f"{y}\n")


# Convenience functions
def remesh_arrays(triangles: np.ndarray, 
                  x_coords: np.ndarray, 
                  y_coords: np.ndarray,
                  return_2d: bool = True) -> Dict[str, Union[np.ndarray, int]]:
    """
    Convenience function for remeshing NumPy arrays.
    
    See BamgRemesher.remesh() for details.
    """
    remesher = BamgRemesher()
    return remesher.remesh(triangles, x_coords, y_coords, return_2d=return_2d)


def remesh_from_files(triangle_file: str = "mesh0t.txt",
                      x_file: str = "mesh0x.txt", 
                      y_file: str = "mesh0y.txt",
                      return_2d: bool = True) -> Dict[str, Union[np.ndarray, int]]:
    """
    Convenience function for remeshing from text files.
    
    See BamgRemesher.remesh_from_file() for details.
    """
    remesher = BamgRemesher()
    return remesher.remesh_from_file(triangle_file, x_file, y_file, return_2d=return_2d)