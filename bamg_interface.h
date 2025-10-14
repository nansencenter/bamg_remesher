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
    int number_of_elements;
    int number_of_nodes;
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
    
    std::cout << "Mesh - created\n";
    
    std::cout << "Create mesh\n";
    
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
    
    std::cout << "Mesh - created\n";
    
    return bamgObjs;
}

// Function to perform remeshing with Bamgx
inline void performRemeshing(BamgObjects& bamgObjs) {
    std::cout << "Remeshing\n";
    
    // Create output objects
    bamgObjs.bamggeom_out = new BamgGeom();
    bamgObjs.bamgmesh_out = new BamgMesh();
    bamgObjs.bamgopt = new BamgOpts();
    
    // Set remeshing parameters
    bamgObjs.bamgopt->Crack             = 0;
    bamgObjs.bamgopt->anisomax          = 1e30;
    bamgObjs.bamgopt->coeff             = 1;
    bamgObjs.bamgopt->cutoff            = 1e-5;
    //bamgObjs.bamgopt->err               = 0.01;
    bamgObjs.bamgopt->errg              = 0.1;
    bamgObjs.bamgopt->field             = NULL;
    bamgObjs.bamgopt->gradation         = 1.5;
    bamgObjs.bamgopt->Hessiantype       = 0;
    bamgObjs.bamgopt->hmin              = 0.06;
    bamgObjs.bamgopt->hmax              = 0.08;
    bamgObjs.bamgopt->hminVertices      = NULL;
    bamgObjs.bamgopt->hmaxVertices      = NULL;
    bamgObjs.bamgopt->hVertices         = NULL;
    bamgObjs.bamgopt->KeepVertices      = 1;
    bamgObjs.bamgopt->MaxCornerAngle    = 10;
    bamgObjs.bamgopt->maxnbv            = 1e7;
    bamgObjs.bamgopt->maxsubdiv         = 10;
    bamgObjs.bamgopt->metric            = NULL;
    bamgObjs.bamgopt->Metrictype        = 0;
    bamgObjs.bamgopt->nbjacobi          = 1;
    bamgObjs.bamgopt->nbsmooth          = 3;
    bamgObjs.bamgopt->omega             = 1.8;
    bamgObjs.bamgopt->power             = 1.;
    bamgObjs.bamgopt->splitcorners      = 1; //the Devil!  Changed to 0, original 1 Phil
    bamgObjs.bamgopt->geometricalmetric = 0;
    bamgObjs.bamgopt->random            = true;
    bamgObjs.bamgopt->verbose           = 0;//vm["debugging.bamg_verbose"].as<int>();
    
    // Check options and run remeshing
    bamgObjs.bamgopt->Check();
    Bamgx(bamgObjs.bamgmesh_out, bamgObjs.bamggeom_out, 
          bamgObjs.bamgmesh_inp, bamgObjs.bamggeom_inp, bamgObjs.bamgopt);
    
    std::cout << "Remeshing - done\n";
}

// Function to convert BAMG objects back to MeshData
inline MeshData convertBamgObjectsToMeshData(const BamgObjects& bamgObjs) {
    MeshData meshData;
    
    // Get sizes from output mesh
    meshData.number_of_nodes = bamgObjs.bamgmesh_out->VerticesSize[0];
    meshData.number_of_elements = bamgObjs.bamgmesh_out->TrianglesSize[0];
    
    // Resize vectors
    meshData.coordX.resize(meshData.number_of_nodes);
    meshData.coordY.resize(meshData.number_of_nodes);
    meshData.indexTr.resize(meshData.number_of_elements * 3);
    
    // Copy coordinates
    for (int i = 0; i < meshData.number_of_nodes; ++i) {
        meshData.coordX[i] = bamgObjs.bamgmesh_out->Vertices[3*i+0];
        meshData.coordY[i] = bamgObjs.bamgmesh_out->Vertices[3*i+1];
    }
    
    // Copy triangles
    for (int tr = 0; tr < meshData.number_of_elements; ++tr) {
        meshData.indexTr[3*tr+0] = bamgObjs.bamgmesh_out->Triangles[4*tr+0];
        meshData.indexTr[3*tr+1] = bamgObjs.bamgmesh_out->Triangles[4*tr+1];
        meshData.indexTr[3*tr+2] = bamgObjs.bamgmesh_out->Triangles[4*tr+2];
    }

    return meshData;
}

// Combined function that does everything
inline MeshData initAndRemesh(const MeshData& meshData) {
    BamgObjects bamgObjs = createInitialMesh(meshData);
    performRemeshing(bamgObjs);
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

#endif // BAMG_INTERFACE_H