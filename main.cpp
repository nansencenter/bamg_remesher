/* -*- mode: c++; coding: utf-8; tab-width: 4; indent-tabs-mode: nil; c-basic-offset: 4; show-trailing-whitespace: t -*- vim: set fenc=utf-8 ft=cpp et sw=4 ts=4 sts=4: */

/**
 * @file   main.cpp
 * @author Abdoulaye Samake <abdoulaye.samake@nersc.no>
 * @date   Mon Aug 24 11:05:03 2015
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <Bamgx.h>

// ----------------------------------------------------------------------------------------
//! Main.cpp: Example of using BAMG as a library
// ----------------------------------------------------------------------------------------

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

// Function prototypes
MeshData readTextFiles();

BamgObjects createInitialMesh(const MeshData& meshData);
void performRemeshing(BamgObjects& bamgObjs);
MeshData convertBamgObjectsToMeshData(const BamgObjects& bamgObjs);
MeshData initAndRemesh(const MeshData& meshData);

void writeTextFiles(const MeshData& meshData);

// Function to read text files
MeshData readTextFiles() {
    MeshData meshData;
    
    std::cout << "Start reading\n";
    
    // Read triangle indices
    std::ifstream txt_file("mesh0t.txt");
    txt_file >> meshData.number_of_elements;
    meshData.indexTr.resize(meshData.number_of_elements);
    for (int i = 0; i < meshData.number_of_elements; ++i) {
        txt_file >> meshData.indexTr[i];
    }
    txt_file.close();

    // Read X coordinates
    txt_file.open("mesh0x.txt");
    int number_of_nodes_x;
    txt_file >> number_of_nodes_x;
    meshData.coordX.resize(number_of_nodes_x);
    for (int i = 0; i < number_of_nodes_x; ++i) {
        txt_file >> meshData.coordX[i];
    }
    txt_file.close();

    // Read Y coordinates
    txt_file.open("mesh0y.txt");
    int number_of_nodes_y;
    txt_file >> number_of_nodes_y;
    meshData.coordY.resize(number_of_nodes_y);
    for (int i = 0; i < number_of_nodes_y; ++i) {
        txt_file >> meshData.coordY[i];
    }
    txt_file.close();
    
    meshData.number_of_nodes = meshData.coordX.size();
    std::cout << "Reading - done\n";
    
    return meshData;
}

// Function to create BAMG objects and perform remeshing
MeshData initAndRemesh(const MeshData& meshData){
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

// Function to create initial mesh
BamgObjects createInitialMesh(const MeshData& meshData) {
    BamgObjects bamgObjs;
    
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
void performRemeshing(BamgObjects& bamgObjs) {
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

// Convert BAMG mesh data to MeshData
MeshData convertBamgObjectsToMeshData(const BamgObjects& bamgObjs){
    MeshData meshData;
    meshData.number_of_elements = bamgObjs.bamgmesh_out->TrianglesSize[0];
    meshData.number_of_nodes = bamgObjs.bamgmesh_out->VerticesSize[0];
    meshData.coordX.resize(meshData.number_of_nodes);
    meshData.coordY.resize(meshData.number_of_nodes);
    meshData.indexTr.resize(meshData.number_of_elements * 3);

    for (int i = 0; i < meshData.number_of_nodes; ++i) {
        meshData.coordX[i] = bamgObjs.bamgmesh_out->Vertices[3*i+0];
        meshData.coordY[i] = bamgObjs.bamgmesh_out->Vertices[3*i+1];
    }

    for (int tr = 0; tr < meshData.number_of_elements; ++tr) {
        meshData.indexTr[3*tr+0] = bamgObjs.bamgmesh_out->Triangles[4*tr+0];
        meshData.indexTr[3*tr+1] = bamgObjs.bamgmesh_out->Triangles[4*tr+1];
        meshData.indexTr[3*tr+2] = bamgObjs.bamgmesh_out->Triangles[4*tr+2];
    }

    return meshData;
}

// Write text files
void writeTextFiles(const MeshData& meshData) {
    std::cout << "Write files\n";
    
    // Write X coordinates
    std::ofstream elements_out("mesh1x.txt");
    elements_out << meshData.number_of_nodes << "\n";
    for (int i = 0; i < meshData.number_of_nodes; ++i) {
        elements_out << meshData.coordX[i] << "\n";
    }
    elements_out.close();

    // Write Y coordinates
    elements_out.open("mesh1y.txt");
    elements_out << meshData.number_of_nodes << "\n";
    for (int i = 0; i < meshData.number_of_nodes; ++i) {
        elements_out << meshData.coordY[i] << "\n";
    }
    elements_out.close();

    // Write triangle elements
    elements_out.open("mesh1t.txt");
    elements_out << meshData.number_of_elements << "\n";
    for (int tr=0; tr<meshData.number_of_elements; ++tr)
    {
        elements_out << meshData.indexTr[3*tr+0] << "\n"
                     << meshData.indexTr[3*tr+1] << "\n"
                     << meshData.indexTr[3*tr+2] << "\n";
    }
    elements_out.close();
    
    std::cout << "Writing - done\n";
}

// Main function - orchestrates the four operations
int main(int argc, char** argv) {
    MeshData meshData = readTextFiles();
    MeshData meshDataOut = initAndRemesh(meshData);
    writeTextFiles(meshDataOut);
    return 0;
}//main
