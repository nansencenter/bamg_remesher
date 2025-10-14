"""
Python wrapper for BAMG mesh remeshing library.

This module provides a high-level interface to the BAMG remeshing functionality
using NumPy arrays for input and output.
"""

import numpy as np
from typing import Dict, Tuple, Union, Optional

try:
    # Import the compiled Cython extension
    from remesher_cython import py_init_and_remesh, py_init_and_remesh_2d
    _EXTENSION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Cython extension not available: {e}")
    print("Please build the extension using: python setup.py build_ext --inplace")
    _EXTENSION_AVAILABLE = False


class BamgOpts:
    """
    Configuration options for BAMG mesh remeshing.
    
    This class contains all the remeshing parameters that can be passed to BAMG.
    Default values are based on the performRemeshing function settings.
    """
    
    def __init__(self,
                 crack: int = 0,
                 anisomax: float = 1e30,
                 coeff: float = 1.0,
                 cutoff: float = 1e-5,
                 errg: float = 0.1,
                 gradation: float = 1.5,
                 hessiantype: int = 0,
                 hmin: float = 0.06,
                 hmax: float = 0.08,
                 keepvertices: int = 1,
                 maxcornerangle: int = 10,
                 maxnbv: float = 1e7,
                 maxsubdiv: int = 10,
                 metrictype: int = 0,
                 nbjacobi: int = 1,
                 nbsmooth: int = 3,
                 omega: float = 1.8,
                 power: float = 1.0,
                 splitcorners: int = 1,
                 geometricalmetric: int = 0,
                 random: bool = True,
                 verbose: int = 0):
        """
        Initialize BAMG remeshing options.
        
        Parameters:
        -----------
        crack : int, default=0
            Crack handling mode
        anisomax : float, default=1e30
            Maximum anisotropy ratio
        coeff : float, default=1.0
            Scaling coefficient
        cutoff : float, default=1e-5
            Cutoff threshold
        errg : float, default=0.1
            Geometric error tolerance
        gradation : float, default=1.5
            Size gradation parameter (controls size transitions)
        hessiantype : int, default=0
            Hessian computation type
        hmin : float, default=0.06
            Minimum element size
        hmax : float, default=0.08
            Maximum element size
        keepvertices : int, default=1
            Whether to preserve input vertices
        maxcornerangle : int, default=10
            Maximum corner angle in degrees
        maxnbv : float, default=1e7
            Maximum number of vertices
        maxsubdiv : int, default=10
            Maximum subdivision levels
        metrictype : int, default=0
            Metric tensor type
        nbjacobi : int, default=1
            Number of Jacobi iterations
        nbsmooth : int, default=3
            Number of smoothing iterations
        omega : float, default=1.8
            Relaxation parameter
        power : float, default=1.0
            Power parameter for metrics
        splitcorners : int, default=1
            Whether to split corners (critical for quality)
        geometricalmetric : int, default=0
            Use geometrical metric
        random : bool, default=True
            Use random point insertion
        verbose : int, default=0
            Verbosity level (0=quiet, higher=more verbose)
        """
        self.crack = crack
        self.anisomax = anisomax
        self.coeff = coeff
        self.cutoff = cutoff
        self.errg = errg
        self.gradation = gradation
        self.hessiantype = hessiantype
        self.hmin = hmin
        self.hmax = hmax
        self.keepvertices = keepvertices
        self.maxcornerangle = maxcornerangle
        self.maxnbv = maxnbv
        self.maxsubdiv = maxsubdiv
        self.metrictype = metrictype
        self.nbjacobi = nbjacobi
        self.nbsmooth = nbsmooth
        self.omega = omega
        self.power = power
        self.splitcorners = splitcorners
        self.geometricalmetric = geometricalmetric
        self.random = random
        self.verbose = verbose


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
               opts: Optional[BamgOpts] = None) -> Dict[str, Union[np.ndarray, int]]:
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
        opts : BamgOpts, optional
            Remeshing options. If None, default options are used.
        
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
        
        # Using default options
        >>> triangles = np.array([[0, 1, 2], [1, 3, 2]], dtype=np.int32)
        >>> x = np.array([0.0, 1.0, 0.0, 1.0])
        >>> y = np.array([0.0, 0.0, 1.0, 1.0])
        >>> result = remesher.remesh(triangles, x, y)
        
        # Using custom options
        >>> opts = BamgOpts(hmin=0.1, hmax=0.2, gradation=2.0)
        >>> result = remesher.remesh(triangles, x, y, opts)
        
        """
        
        # Use default options if none provided
        if opts is None:
            opts = BamgOpts()
        
        # Validate inputs
        triangles = np.asarray(triangles, dtype=np.int32)
        x_coords = np.asarray(x_coords, dtype=np.float64)
        y_coords = np.asarray(y_coords, dtype=np.float64)
        
        if x_coords.shape != y_coords.shape:
            raise ValueError("x_coords and y_coords must have the same shape")
        
        if x_coords.ndim != 1:
            raise ValueError("x_coords and y_coords must be 1D arrays")
        
        # Convert BamgOpts to dictionary for Cython
        opts_dict = {
            'crack': opts.crack,
            'anisomax': opts.anisomax,
            'coeff': opts.coeff,
            'cutoff': opts.cutoff,
            'errg': opts.errg,
            'gradation': opts.gradation,
            'hessiantype': opts.hessiantype,
            'hmin': opts.hmin,
            'hmax': opts.hmax,
            'keepvertices': opts.keepvertices,
            'maxcornerangle': opts.maxcornerangle,
            'maxnbv': opts.maxnbv,
            'maxsubdiv': opts.maxsubdiv,
            'metrictype': opts.metrictype,
            'nbjacobi': opts.nbjacobi,
            'nbsmooth': opts.nbsmooth,
            'omega': opts.omega,
            'power': opts.power,
            'splitcorners': opts.splitcorners,
            'geometricalmetric': opts.geometricalmetric,
            'random': opts.random,
            'verbose': opts.verbose
        }
        
        # Handle different triangle array formats
        return py_init_and_remesh_2d(triangles, x_coords, y_coords, opts_dict)
    
