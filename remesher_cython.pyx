# cython: language_level=3
# distutils: language=c++

import numpy as np
cimport numpy as cnp
from libcpp.vector cimport vector

# Make numpy arrays available
cnp.import_array()

# Declare the C++ structures and functions
cdef extern from "bamg_interface.h":
    struct MeshData:
        vector[int] indexTr
        vector[double] coordX
        vector[double] coordY
    
    struct BamgOptsData:
        int crack
        double anisomax
        double coeff
        double cutoff
        double errg
        double gradation
        int hessiantype
        double hmin
        double hmax
        int keepvertices
        int maxcornerangle
        double maxnbv
        int maxsubdiv
        int metrictype
        int nbjacobi
        int nbsmooth
        double omega
        double power
        int splitcorners
        int geometricalmetric
        int random
        int verbose
        BamgOptsData() except +
    
    MeshData initAndRemesh(const MeshData& meshData, const BamgOptsData& optsData) except +

def py_init_and_remesh(cnp.ndarray[int, ndim=2] triangles,
                       cnp.ndarray[double, ndim=1] x_coords,
                       cnp.ndarray[double, ndim=1] y_coords,
                       opts=None):
    """
    Python wrapper for initAndRemesh function.
    
    Parameters:
    -----------
    triangles : numpy.ndarray (int)
        Triangle connectivity array (Nx3 array of triangle indices)
    x_coords : numpy.ndarray (double)
        X coordinates of mesh vertices
    y_coords : numpy.ndarray (double)
        Y coordinates of mesh vertices
    opts : BamgOpts
        BAMG options.
    
    Returns:
    --------
    dict : Dictionary containing remeshed data
        'triangles': numpy array of triangle connectivity
        'x_coords': numpy array of X coordinates
        'y_coords': numpy array of Y coordinates
    """
    cdef cnp.ndarray[int, ndim=1] tri_flat = triangles.flatten() + 1

    # Ensure arrays are contiguous
    cdef cnp.ndarray[int, ndim=1] tri_contig = np.ascontiguousarray(tri_flat, dtype=np.int32)
    cdef cnp.ndarray[double, ndim=1] x_contig = np.ascontiguousarray(x_coords, dtype=np.float64)
    cdef cnp.ndarray[double, ndim=1] y_contig = np.ascontiguousarray(y_coords, dtype=np.float64)
    
    # Create MeshData structure
    cdef MeshData input_mesh
    
    # Fill the input mesh data
    input_mesh.indexTr.resize(tri_contig.shape[0])
    input_mesh.coordX.resize(x_contig.shape[0])
    input_mesh.coordY.resize(y_contig.shape[0])
    
    cdef int i
    for i in range(tri_contig.shape[0]):
        input_mesh.indexTr[i] = tri_contig[i]
    
    for i in range(x_contig.shape[0]):
        input_mesh.coordX[i] = x_contig[i]
    
    for i in range(y_contig.shape[0]):
        input_mesh.coordY[i] = y_contig[i]
    
    # Declare variables
    cdef MeshData output_mesh
    cdef BamgOptsData opts_data
    
    # Handle options
    opts_data = BamgOptsData(
        crack = opts.crack,
        anisomax = opts.anisomax,
        coeff = opts.coeff,
        cutoff = opts.cutoff,
        errg = opts.errg,
        gradation = opts.gradation,
        hessiantype = opts.hessiantype,
        hmin = opts.hmin,
        hmax = opts.hmax,
        keepvertices = opts.keepvertices,
        maxcornerangle = opts.maxcornerangle,
        maxnbv = opts.maxnbv,
        maxsubdiv = opts.maxsubdiv,
        metrictype = opts.metrictype,
        nbjacobi = opts.nbjacobi,
        nbsmooth = opts.nbsmooth,
        omega = opts.omega,
        power = opts.power,
        splitcorners = opts.splitcorners,
        geometricalmetric = opts.geometricalmetric,
        random = opts.random,
        verbose = opts.verbose,
    )
    
    # Call the C++ function with custom options
    output_mesh = initAndRemesh(input_mesh, opts_data)
    
    # Convert output back to numpy arrays
    cdef int num_triangles = output_mesh.indexTr.size() // 3
    cdef int num_nodes = output_mesh.coordX.size()
    
    # Create output numpy arrays
    output_triangles = np.zeros(num_triangles * 3, dtype=np.int32)
    output_x = np.zeros(num_nodes, dtype=np.float64)
    output_y = np.zeros(num_nodes, dtype=np.float64)
    
    # Copy data from C++ vectors to numpy arrays
    for i in range(num_triangles * 3):
        output_triangles[i] = output_mesh.indexTr[i]
    
    for i in range(num_nodes):
        output_x[i] = output_mesh.coordX[i]
        output_y[i] = output_mesh.coordY[i]
    
    return {
        'triangles': output_triangles.reshape(-1, 3) - 1,
        'x_coords': output_x,
        'y_coords': output_y
    }
