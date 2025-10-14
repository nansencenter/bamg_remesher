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
        int number_of_elements
        int number_of_nodes
    
    MeshData initAndRemesh(const MeshData& meshData) except +

def py_init_and_remesh(cnp.ndarray[int, ndim=1] triangles,
                       cnp.ndarray[double, ndim=1] x_coords,
                       cnp.ndarray[double, ndim=1] y_coords):
    """
    Python wrapper for initAndRemesh function.
    
    Parameters:
    -----------
    triangles : numpy.ndarray (int)
        Triangle connectivity array (flat array of triangle indices)
    x_coords : numpy.ndarray (double)
        X coordinates of mesh vertices
    y_coords : numpy.ndarray (double)
        Y coordinates of mesh vertices
    
    Returns:
    --------
    dict : Dictionary containing remeshed data
        'triangles': numpy array of triangle connectivity
        'x_coords': numpy array of X coordinates
        'y_coords': numpy array of Y coordinates
        'num_elements': number of triangles
        'num_nodes': number of vertices
    """
    
    # Ensure arrays are contiguous
    cdef cnp.ndarray[int, ndim=1] tri_contig = np.ascontiguousarray(triangles, dtype=np.int32)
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
    
    input_mesh.number_of_elements = tri_contig.shape[0] // 3
    input_mesh.number_of_nodes = x_contig.shape[0]
    
    # Call the C++ function
    cdef MeshData output_mesh = initAndRemesh(input_mesh)
    
    # Convert output back to numpy arrays
    cdef int num_triangles = output_mesh.number_of_elements
    cdef int num_nodes = output_mesh.number_of_nodes
    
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
        'triangles': output_triangles,
        'x_coords': output_x,
        'y_coords': output_y,
        'num_elements': num_triangles,
        'num_nodes': num_nodes
    }

def py_init_and_remesh_2d(cnp.ndarray[int, ndim=2] triangles,
                          cnp.ndarray[double, ndim=1] x_coords,
                          cnp.ndarray[double, ndim=1] y_coords):
    """
    Python wrapper for initAndRemesh function with 2D triangle array.
    
    Parameters:
    -----------
    triangles : numpy.ndarray (int, shape=(N, 3))
        Triangle connectivity array (N triangles x 3 vertices)
    x_coords : numpy.ndarray (double)
        X coordinates of mesh vertices
    y_coords : numpy.ndarray (double)
        Y coordinates of mesh vertices
    
    Returns:
    --------
    dict : Dictionary containing remeshed data
        'triangles': numpy array (shape=(M, 3)) of triangle connectivity
        'x_coords': numpy array of X coordinates
        'y_coords': numpy array of Y coordinates
        'num_elements': number of triangles
        'num_nodes': number of vertices
    """
    
    # Flatten triangles array and call the 1D version
    cdef cnp.ndarray[int, ndim=1] tri_flat = triangles.flatten()
    
    result = py_init_and_remesh(tri_flat, x_coords, y_coords)
    
    # Reshape triangles back to 2D
    result['triangles'] = result['triangles'].reshape(-1, 3)
    
    return result