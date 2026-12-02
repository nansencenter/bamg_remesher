# cython: language_level=3
# distutils: language=c++
"""
Private low-level binding to the BAMG library.

Use the public API in bamg_remesher instead: it validates inputs and
supplies default options.
"""

import numpy as np
from libcpp.map cimport map
from libcpp.string cimport string

cdef extern from "bamg_options.h":
    # option name -> value; names are validated in C++ (see BAMG_OPTS_FIELDS)
    ctypedef map[string, double] BamgOptsData

    cppclass BamgOpts:
        BamgOpts() except +
        void Check() except +

    cppclass BamgGeom:
        BamgGeom() except +

    cppclass BamgMesh:
        BamgMesh() except +
        int VerticesSize[2]
        double* Vertices      # rows of (x, y, ref)
        int TrianglesSize[2]
        double* Triangles     # rows of (v1, v2, v3, ref), one-based

    void applyOptions(BamgOpts* opts, const BamgOptsData& optsData) except +
    int Bamgx(BamgMesh* bamgmesh_out, BamgGeom* bamggeom_out,
              BamgMesh* bamgmesh_in, BamgGeom* bamggeom_in,
              BamgOpts* bamgopts) except +

cdef extern from "Geometry.h" namespace "bamg":
    cppclass Geometry:
        void WriteGeometry(BamgGeom* bamggeom, BamgOpts* bamgopts) except +

cdef extern from "Mesh.h" namespace "bamg":
    cppclass Mesh:
        Geometry Gh           # a reference member in C++; only used for access
        Mesh(int* index, double* x, double* y, int nods, int nels) except +
        void WriteMesh(BamgMesh* bamgmesh, BamgOpts* bamgopts) except +


def remesh(const double[::1] x,
           const double[::1] y,
           const int[:, ::1] triangles,
           dict opts):
    """
    Remesh with BAMG.

    x, y      : contiguous float64 arrays of vertex coordinates
    triangles : contiguous int32 array (N, 3), zero-based vertex indices
    opts      : {option name: value}, names as in BAMG_OPTS_FIELDS

    Returns (x, y, triangles) with the same conventions.
    """
    cdef BamgOptsData opts_data = {k.encode(): v for k, v in opts.items()}
    cdef int[:, ::1] index = np.add(triangles, 1, dtype=np.int32)  # BAMG is one-based

    cdef Mesh* mesh = NULL
    cdef BamgOpts* opts_inp = NULL
    cdef BamgGeom* geom_inp = NULL
    cdef BamgMesh* mesh_inp = NULL
    cdef BamgOpts* opts_out = NULL
    cdef BamgGeom* geom_out = NULL
    cdef BamgMesh* mesh_out = NULL
    try:
        # Input mesh and geometry
        mesh = new Mesh(&index[0, 0], <double*>&x[0], <double*>&y[0],
                        x.shape[0], index.shape[0])
        opts_inp = new BamgOpts()
        geom_inp = new BamgGeom()
        mesh_inp = new BamgMesh()
        mesh.Gh.WriteGeometry(geom_inp, opts_inp)
        mesh.WriteMesh(mesh_inp, opts_inp)

        # Remesh
        opts_out = new BamgOpts()
        applyOptions(opts_out, opts_data)
        opts_out.Check()
        geom_out = new BamgGeom()
        mesh_out = new BamgMesh()
        Bamgx(mesh_out, geom_out, mesh_inp, geom_inp, opts_out)

        # Copy output into numpy arrays
        vertices = np.asarray(<double[:mesh_out.VerticesSize[0], :3]> mesh_out.Vertices)
        tri = np.asarray(<double[:mesh_out.TrianglesSize[0], :4]> mesh_out.Triangles)
        return (vertices[:, 0].copy(),
                vertices[:, 1].copy(),
                tri[:, :3].astype(np.int32) - 1)
    finally:
        del mesh, opts_inp, geom_inp, mesh_inp, opts_out, geom_out, mesh_out
