/* -*- mode: c++; coding: utf-8; tab-width: 4; indent-tabs-mode: nil; c-basic-offset: 4 -*- */

/**
 * @file   bamg_options.h
 * @brief  Header-only mapping of option names (as in bamg_remesher.BamgOpts)
 *         to BamgOpts members. Used by _bamg.pyx.
 */

#ifndef BAMG_OPTIONS_H
#define BAMG_OPTIONS_H

#include <map>
#include <stdexcept>
#include <string>
#include <Bamgx.h>
#include <BamgOpts.h>

// Option name -> value. Values are cast to the type of the BamgOpts member.
typedef std::map<std::string, double> BamgOptsData;

// Single list of supported options: X(python_name, BamgOpts_member)
#define BAMG_OPTS_FIELDS(X)                 \
    X(crack,             Crack)             \
    X(anisomax,          anisomax)          \
    X(coeff,             coeff)             \
    X(cutoff,            cutoff)            \
    X(errg,              errg)              \
    X(gradation,         gradation)         \
    X(hessiantype,       Hessiantype)       \
    X(hmin,              hmin)              \
    X(hmax,              hmax)              \
    X(keepvertices,      KeepVertices)      \
    X(maxcornerangle,    MaxCornerAngle)    \
    X(maxnbv,            maxnbv)            \
    X(maxsubdiv,         maxsubdiv)         \
    X(metrictype,        Metrictype)        \
    X(nbjacobi,          nbjacobi)          \
    X(nbsmooth,          nbsmooth)          \
    X(omega,             omega)             \
    X(power,             power)             \
    X(splitcorners,      splitcorners)      \
    X(geometricalmetric, geometricalmetric) \
    X(random,            random)            \
    X(verbose,           verbose)           \
    X(nthreads,          nthreads)

// Copy options into BamgOpts; throws std::invalid_argument on unknown names
inline void applyOptions(BamgOpts* opts, const BamgOptsData& optsData) {
    for (BamgOptsData::const_iterator it = optsData.begin(); it != optsData.end(); ++it) {
#define X(name, member)                                                        \
        if (it->first == #name) {                                              \
            opts->member = static_cast<decltype(opts->member)>(it->second);    \
            continue;                                                          \
        }
        BAMG_OPTS_FIELDS(X)
#undef X
        throw std::invalid_argument("Unknown BAMG option: " + it->first);
    }
}

#endif // BAMG_OPTIONS_H
