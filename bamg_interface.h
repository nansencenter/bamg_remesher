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

BamgObjects createInitialMesh(const MeshData& meshData);
void performRemeshing(BamgObjects& bamgObjs, const BamgOptsData& optsData);
MeshData convertBamgObjectsToMeshData(const BamgObjects& bamgObjs);
MeshData initAndRemesh(const MeshData& meshData, const BamgOptsData& optsData);

#endif // BAMG_INTERFACE_H