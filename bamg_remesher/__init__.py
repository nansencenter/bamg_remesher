"""
Python interface to the BAMG remeshing library.

    >>> from bamg_remesher import remesh, BamgOpts
    >>> x2, y2, t2 = remesh(x, y, triangles, BamgOpts(hmin=0.1, hmax=0.2))
"""

from dataclasses import asdict, dataclass
from typing import Optional, Tuple

import numpy as np

from ._bamg import remesh as _remesh


@dataclass
class BamgOpts:
    """
    Configuration options for BAMG mesh remeshing.

    This class contains all the remeshing parameters that can be passed to BAMG.
    Default values are based on the performRemeshing function settings.
    Field names must match those in BAMG_OPTS_FIELDS (bamg_interface.h).

    Attributes:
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
    nthreads : int, default=0
        Number of threads for the parallel parts of remeshing (0 = all CPUs).
        Results do not depend on it.
    """

    crack: int = 0
    anisomax: float = 1e30
    coeff: float = 1.0
    cutoff: float = 1e-5
    errg: float = 0.1
    gradation: float = 1.5
    hessiantype: int = 0
    hmin: float = 0.06
    hmax: float = 0.08
    keepvertices: int = 1
    maxcornerangle: int = 10
    maxnbv: float = 1e7
    maxsubdiv: int = 10
    metrictype: int = 0
    nbjacobi: int = 1
    nbsmooth: int = 3
    omega: float = 1.8
    power: float = 1.0
    splitcorners: int = 1
    geometricalmetric: int = 0
    random: bool = True
    verbose: int = 0
    nthreads: int = 0


def remesh(x: np.ndarray,
           y: np.ndarray,
           triangles: np.ndarray,
           opts: Optional[BamgOpts] = None) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Remesh a triangular mesh with BAMG.

    Parameters:
    -----------
    x, y : numpy.ndarray, shape (M,)
        Vertex coordinates
    triangles : numpy.ndarray, shape (N, 3) or (N*3,)
        Triangle connectivity (zero-based vertex indices)
    opts : BamgOpts, optional
        Remeshing options. If None, default options are used.

    Returns:
    --------
    x, y : numpy.ndarray, shape (M2,)
        Coordinates of the new vertices
    triangles : numpy.ndarray, shape (N2, 3)
        Connectivity of the new mesh (zero-based)

    Examples:
    ---------
    >>> triangles = np.array([[0, 1, 2], [1, 3, 2]])
    >>> x = np.array([0.0, 1.0, 0.0, 1.0])
    >>> y = np.array([0.0, 0.0, 1.0, 1.0])
    >>> x2, y2, t2 = remesh(x, y, triangles)
    >>> x3, y3, t3 = remesh(x, y, triangles, BamgOpts(hmin=0.1, hmax=0.2))
    """
    if opts is None:
        opts = BamgOpts()

    x = np.ascontiguousarray(x, dtype=np.float64)
    y = np.ascontiguousarray(y, dtype=np.float64)
    triangles = np.ascontiguousarray(triangles, dtype=np.int32)

    if x.ndim != 1 or x.shape != y.shape:
        raise ValueError("x and y must be 1D arrays of the same length")
    if x.size == 0:
        raise ValueError("mesh must have at least one vertex")
    if triangles.size == 0 or triangles.size % 3 != 0:
        raise ValueError("triangles must be a non-empty (N, 3) or (N*3,) array")
    triangles = triangles.reshape(-1, 3)
    if triangles.min() < 0 or triangles.max() >= x.size:
        raise ValueError("triangle indices must be in [0, len(x))")

    return _remesh(x, y, triangles, asdict(opts))
