/* -*- mode: c++; coding: utf-8; tab-width: 4; indent-tabs-mode: nil; c-basic-offset: 4; show-trailing-whitespace: t -*- vim: set fenc=utf-8 ft=cpp et sw=4 ts=4 sts=4: */

/**
 * @file   main.cpp
 * @author Abdoulaye Samake <abdoulaye.samake@nersc.no>
 * @date   Mon Aug 24 11:05:03 2015
 */

#include <iostream>
#include <fstream>
#include <Bamgx.h>

// ----------------------------------------------------------------------------------------
//! Main.cpp: launches the model run by calling the FiniteElement::run() function
int main(int argc, char** argv )
{
    
    BamgOpts *bamgopt = new BamgOpts();

    bamgopt->Crack             = 0;
    bamgopt->anisomax          = 1e30;
    bamgopt->coeff             = 1;
    bamgopt->cutoff            = 1e-5;
    //bamgopt->err               = 0.01;
    bamgopt->errg              = 0.1;
    bamgopt->field             = NULL;
    bamgopt->gradation         = 1.5;
    bamgopt->Hessiantype       = 0;
    bamgopt->hmin              = 1e-100;
    bamgopt->hmax              = 1e100;
    bamgopt->hminVertices      = NULL;
    bamgopt->hmaxVertices      = NULL;
    bamgopt->hVertices         = NULL;
    bamgopt->KeepVertices      = 1;
    bamgopt->MaxCornerAngle    = 10;
    bamgopt->maxnbv            = 1e7;
    bamgopt->maxsubdiv         = 10;
    bamgopt->metric            = NULL;
    bamgopt->Metrictype        = 0;
    bamgopt->nbjacobi          = 1;
    bamgopt->nbsmooth          = 3;
    bamgopt->omega             = 1.8;
    bamgopt->power             = 1.;
    bamgopt->splitcorners      = 1; //the Devil!  Changed to 0, original 1 Phil
    bamgopt->geometricalmetric = 0;
    bamgopt->random            = true;
    bamgopt->verbose           = 0;//vm["debugging.bamg_verbose"].as<int>();
    bamgopt->Check();

    BamgOpts* bamgopts = new BamgOpts();
    BamgGeom* bamggeom = new BamgGeom();
    BamgMesh* bamgmesh = new BamgMesh();

    BamgGeom* bamggeom_root = new BamgGeom();
    BamgMesh* bamgmesh_root = new BamgMesh();

    BamgOpts* bamgopt_previous = new BamgOpts();
    BamgGeom* bamggeom_previous = new BamgGeom();
    BamgMesh* bamgmesh_previous = new BamgMesh();

    std::vector<int>   indexTr;
    std::vector<double> coordX;
    std::vector<double> coordY;

    std::ifstream txt_file("elements.txt");
    int number_of_elements;
    txt_file >> number_of_elements;
    indexTr.resize(number_of_elements);
    for (int i = 0; i < number_of_elements; ++i) {
        txt_file >> indexTr[i];
    }
    txt_file.close();

    txt_file.open("Nodes_x.txt");
    int number_of_nodes_x;
    txt_file >> number_of_nodes_x;
    coordX.resize(number_of_nodes_x);
    for (int i = 0; i < number_of_nodes_x; ++i) {
        txt_file >> coordX[i];
    }
    txt_file.close();

    txt_file.open("Nodes_y.txt");
    int number_of_nodes_y;
    txt_file >> number_of_nodes_y;
    coordY.resize(number_of_nodes_y);
    for (int i = 0; i < number_of_nodes_y; ++i) {
        txt_file >> coordY[i];
    }
    txt_file.close();
    std::cout << "After Reading \n";

    bamg::Mesh Th(&indexTr[0], &coordX[0], &coordY[0], coordX.size(), indexTr.size()/3);
    std::cout << "After Mesh Th \n";

    Th.Gh.WriteGeometry(bamggeom_root, bamgopts);
    std::cout << "After WriteGeometry\n";

    Th.WriteMesh(bamgmesh_root, bamgopts);
    std::cout << "After WriteMesh\n";

    delete bamgopt_previous;
    delete bamggeom_previous;
    delete bamgmesh_previous;

    bamgopt_previous = new BamgOpts();
    bamggeom_previous = new BamgGeom();
    bamgmesh_previous = new BamgMesh();

    *bamgmesh_previous = *bamgmesh_root;
    *bamggeom_previous = *bamggeom_root;
    *bamgopt_previous = *bamgopt;
    std::cout << "After bamgopt_previous\n";

    bamgopt->hmin = 20000.;
    bamgopt->hmax = 30000.;
    std::cout << "After bamgopt->hmin\n";

    Bamgx(bamgmesh_root,bamggeom_root,bamgmesh_previous,bamggeom_previous,bamgopt);
    std::cout << "Upper BAMGMESH done\n";

        std::ofstream elements_out("coords_x_new.txt");
    elements_out << bamgmesh_root->VerticesSize[0] << "\n";
    for (int i = 0; i < bamgmesh_root->VerticesSize[0]; ++i) {
        elements_out << bamgmesh_root->Vertices[3*i+0] << "\n";
    }
    elements_out.close();

    elements_out.open("coords_y_new.txt");
    elements_out << bamgmesh_root->VerticesSize[0] << "\n";
    for (int i = 0; i < bamgmesh_root->VerticesSize[0]; ++i) {
        elements_out << bamgmesh_root->Vertices[3*i+1] << "\n";
    }
    elements_out.close();
    std::cout << "y_coords done\n";

    elements_out.open("elements_new.txt");
    elements_out << bamgmesh_root->TrianglesSize[0] << "\n";
    for (int tr=0; tr<bamgmesh_root->TrianglesSize[0]; ++tr)
    {
        elements_out << bamgmesh_root->Triangles[4*tr+0] << "\n"
                     << bamgmesh_root->Triangles[4*tr+1] << "\n"
                     << bamgmesh_root->Triangles[4*tr+2] << "\n";
    }
    elements_out.close();
    std::cout << "elements done\n";

}//main
