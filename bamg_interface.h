/* -*- mode: c++; coding: utf-8; tab-width: 4; indent-tabs-mode: nil; c-basic-offset: 4; show-trailing-whitespace: t -*- vim: set fenc=utf-8 ft=cpp et sw=4 ts=4 sts=4: */

/**
 * @file   bamg_interface.h
 * @brief  Header-only interface for BAMG remeshing functionality
 * @author Generated for Python extension
 */

#ifndef BAMG_INTERFACE_H
#define BAMG_INTERFACE_H

#include <iostream>
#include <fstream>
#include <vector>
#include <Bamgx.h>

// Structure to hold mesh data
struct MeshData {
    std::vector<int> indexTr;
    std::vector<double> coordX;
    std::vector<double> coordY;
};

// Structure to hold BAMG remeshing options
struct BamgOptsData {
    int crack;
    double anisomax;
    double coeff;
    double cutoff;
    double errg;
    double gradation;
    int hessiantype;
    double hmin;
    double hmax;
    int keepvertices;
    int maxcornerangle;
    double maxnbv;
    int maxsubdiv;
    int metrictype;
    int nbjacobi;
    int nbsmooth;
    double omega;
    double power;
    int splitcorners;
    int geometricalmetric;
    bool random;
    int verbose;
    
    // Default constructor with default values
    BamgOptsData() :
        crack(0),
        anisomax(1e30),
        coeff(1.0),
        cutoff(1e-5),
        errg(0.1),
        gradation(1.5),
        hessiantype(0),
        hmin(0.06),
        hmax(0.08),
        keepvertices(1),
        maxcornerangle(10),
        maxnbv(1e7),
        maxsubdiv(10),
        metrictype(0),
        nbjacobi(1),
        nbsmooth(3),
        omega(1.8),
        power(1.0),
        splitcorners(1),
        geometricalmetric(0),
        random(true),
        verbose(0) {}
};

// Structure to hold BAMG objects
struct BamgObjects {
    BamgOpts* bamgopts_inp;
    BamgGeom* bamggeom_inp;
    BamgMesh* bamgmesh_inp;
    BamgGeom* bamggeom_out;
    BamgMesh* bamgmesh_out;
    BamgOpts* bamgopt;
    bamg::Mesh* mesh;
};

// Function to create initial mesh
inline BamgObjects createInitialMesh(const MeshData& meshData) {
    BamgObjects bamgObjs;

    // Create mesh object
    bamgObjs.mesh = new bamg::Mesh(const_cast<int*>(&meshData.indexTr[0]), 
                                   const_cast<double*>(&meshData.coordX[0]), 
                                   const_cast<double*>(&meshData.coordY[0]), 
                                   meshData.coordX.size(), 
                                   meshData.indexTr.size()/3);
    
    // Create BAMG objects
    bamgObjs.bamgopts_inp = new BamgOpts();
    bamgObjs.bamggeom_inp = new BamgGeom();
    bamgObjs.bamgmesh_inp = new BamgMesh();
    
    // Write geometry and mesh
    bamgObjs.mesh->Gh.WriteGeometry(bamgObjs.bamggeom_inp, bamgObjs.bamgopts_inp);
    bamgObjs.mesh->WriteMesh(bamgObjs.bamgmesh_inp, bamgObjs.bamgopts_inp);
    return bamgObjs;
}

// Function to perform remeshing with Bamgx (custom options)
inline void performRemeshing(BamgObjects& bamgObjs, const BamgOptsData& optsData) {
    // Create output objects
    bamgObjs.bamggeom_out = new BamgGeom();
    bamgObjs.bamgmesh_out = new BamgMesh();
    bamgObjs.bamgopt = new BamgOpts();
    
    // Set remeshing parameters from optsData
    bamgObjs.bamgopt->Crack             = optsData.crack;
    bamgObjs.bamgopt->anisomax          = optsData.anisomax;
    bamgObjs.bamgopt->coeff             = optsData.coeff;
    bamgObjs.bamgopt->cutoff            = optsData.cutoff;
    bamgObjs.bamgopt->errg              = optsData.errg;
    bamgObjs.bamgopt->field             = NULL;
    bamgObjs.bamgopt->gradation         = optsData.gradation;
    bamgObjs.bamgopt->Hessiantype       = optsData.hessiantype;
    bamgObjs.bamgopt->hmin              = optsData.hmin;
    bamgObjs.bamgopt->hmax              = optsData.hmax;
    bamgObjs.bamgopt->hminVertices      = NULL;
    bamgObjs.bamgopt->hmaxVertices      = NULL;
    bamgObjs.bamgopt->hVertices         = NULL;
    bamgObjs.bamgopt->KeepVertices      = optsData.keepvertices;
    bamgObjs.bamgopt->MaxCornerAngle    = optsData.maxcornerangle;
    bamgObjs.bamgopt->maxnbv            = optsData.maxnbv;
    bamgObjs.bamgopt->maxsubdiv         = optsData.maxsubdiv;
    bamgObjs.bamgopt->metric            = NULL;
    bamgObjs.bamgopt->Metrictype        = optsData.metrictype;
    bamgObjs.bamgopt->nbjacobi          = optsData.nbjacobi;
    bamgObjs.bamgopt->nbsmooth          = optsData.nbsmooth;
    bamgObjs.bamgopt->omega             = optsData.omega;
    bamgObjs.bamgopt->power             = optsData.power;
    bamgObjs.bamgopt->splitcorners      = optsData.splitcorners;
    bamgObjs.bamgopt->geometricalmetric = optsData.geometricalmetric;
    bamgObjs.bamgopt->random            = optsData.random;
    bamgObjs.bamgopt->verbose           = optsData.verbose;

    // Check options and run remeshing
    bamgObjs.bamgopt->Check();
    Bamgx(bamgObjs.bamgmesh_out, bamgObjs.bamggeom_out, 
          bamgObjs.bamgmesh_inp, bamgObjs.bamggeom_inp, bamgObjs.bamgopt);
}

// Function to perform remeshing with Bamgx (default options)
inline void performRemeshing(BamgObjects& bamgObjs) {
    BamgOptsData defaultOpts;
    performRemeshing(bamgObjs, defaultOpts);
}

// Function to convert BAMG objects back to MeshData
inline MeshData convertBamgObjectsToMeshData(const BamgObjects& bamgObjs) {
    MeshData meshData;
    
    // Get sizes from output mesh
    int number_of_nodes = bamgObjs.bamgmesh_out->VerticesSize[0];
    int number_of_elements = bamgObjs.bamgmesh_out->TrianglesSize[0];
    
    // Resize vectors
    meshData.coordX.resize(number_of_nodes);
    meshData.coordY.resize(number_of_nodes);
    meshData.indexTr.resize(number_of_elements * 3);
    
    // Copy coordinates
    for (int i = 0; i < number_of_nodes; ++i) {
        meshData.coordX[i] = bamgObjs.bamgmesh_out->Vertices[3*i+0];
        meshData.coordY[i] = bamgObjs.bamgmesh_out->Vertices[3*i+1];
    }
    
    // Copy triangles
    for (int tr = 0; tr < number_of_elements; ++tr) {
        meshData.indexTr[3*tr+0] = bamgObjs.bamgmesh_out->Triangles[4*tr+0];
        meshData.indexTr[3*tr+1] = bamgObjs.bamgmesh_out->Triangles[4*tr+1];
        meshData.indexTr[3*tr+2] = bamgObjs.bamgmesh_out->Triangles[4*tr+2];
    }

    return meshData;
}

// Combined function that does everything (custom options)
inline MeshData initAndRemesh(const MeshData& meshData, const BamgOptsData& optsData) {
    BamgObjects bamgObjs = createInitialMesh(meshData);
    performRemeshing(bamgObjs, optsData);
    MeshData meshDataOut = convertBamgObjectsToMeshData(bamgObjs);

    // Cleanup (optional - could add destructor to BamgObjects)
    delete bamgObjs.mesh;
    delete bamgObjs.bamgopts_inp;
    delete bamgObjs.bamggeom_inp;
    delete bamgObjs.bamgmesh_inp;
    delete bamgObjs.bamggeom_out;
    delete bamgObjs.bamgmesh_out;
    delete bamgObjs.bamgopt;

    return meshDataOut;
}

// Combined function that does everything (default options)
inline MeshData initAndRemesh(const MeshData& meshData) {
    BamgOptsData defaultOpts;
    return initAndRemesh(meshData, defaultOpts);
}

#endif // BAMG_INTERFACE_H