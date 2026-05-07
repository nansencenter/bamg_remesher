#!/usr/bin/env python3
"""
Setup script for building the Cython extension for BAMG remesher.
"""

import os
import sys
import numpy as np
from pathlib import Path
from setuptools import setup, Extension
from Cython.Build import cythonize

# Get the current directory
current_dir = Path(__file__).parent.absolute()

# Define paths
bamg_include_dir = current_dir / "bamg" / "include"
bamg_lib_dir = current_dir / "bamg" / "lib"

# Check if bamg library exists
bamg_lib_path = bamg_lib_dir / "libbamg.so"
bamg_lib_path_dylib = bamg_lib_dir / "libbamg.dylib"

if not (bamg_lib_path.exists() or bamg_lib_path_dylib.exists()):
    print("Error: BAMG library not found. Please build it first using:")
    print("  make -C bamg")
    sys.exit(1)

# Compiler and linker flags
compile_args = [
    "-std=c++14",
    "-O3",
    "-fPIC",
    "-DHAVE_CONFIG_H",
    "-D_MULTITHREADING_",
]

# Platform-specific settings
if sys.platform == "darwin":  # macOS
    # Try to find OpenMP via Homebrew
    homebrew_prefixes = ["/opt/homebrew", "/usr/local"]
    openmp_found = False
    
    for prefix in homebrew_prefixes:
        openmp_lib = Path(prefix) / "lib" / "libomp.dylib"
        if openmp_lib.exists():
            compile_args.extend([
                "-Xpreprocessor", "-fopenmp",
                f"-I{prefix}/include"
            ])
            link_args = [f"-L{prefix}/lib", "-lomp"]
            openmp_found = True
            break
    
    if not openmp_found:
        print("Warning: OpenMP not found. Install with: brew install libomp")
        link_args = []
    
    # macOS-specific rpath
    link_args.extend([
        f"-Wl,-rpath,{bamg_lib_dir}",
        f"-L{bamg_lib_dir}",
        "-lbamg"
    ])

elif sys.platform == "linux":  # Linux
    compile_args.append("-fopenmp")
    link_args = [
        "-fopenmp",
        "-lgomp",
        f"-Wl,-rpath,{bamg_lib_dir}",
        f"-L{bamg_lib_dir}",
        "-lbamg"
    ]

else:
    print(f"Warning: Untested platform {sys.platform}")
    link_args = [
        f"-L{bamg_lib_dir}",
        "-lbamg"
    ]

# Define the extension
extensions = [
    Extension(
        name="remesher_cython",
        sources=[
            "bamg_interface.cpp",
            "remesher_cython.pyx",
            # Using header-only interface to avoid duplicate symbols
        ],
        include_dirs=[
            str(current_dir),  # For bamg_interface.h
            str(bamg_include_dir),
            np.get_include(),
        ],
        library_dirs=[
            str(bamg_lib_dir),
        ],
        libraries=["bamg"],
        extra_compile_args=compile_args,
        extra_link_args=link_args,
        language="c++",
    )
]

# Build the extension
setup(
    name="bamg_remesher",
    version="1.0.0",
    description="Python wrapper for BAMG mesh remeshing library",
    long_description="A Python wrapper for the BAMG (Bidimensional Anisotropic Mesh Generator) library, providing high-quality mesh remeshing capabilities.",
    author="Anton Korosov",
    author_email="korosov@gmail.com",
    url="https://github.com/nansencenter/siage_remesher",
    py_modules=["bamg_remesher"],  # Include the Python module
    ext_modules=cythonize(
        extensions,
        compiler_directives={
            'language_level': 3,
            'boundscheck': False,
            'wraparound': False,
        },
        build_dir="build"
    ),
    zip_safe=False,
    python_requires=">=3.6",
    install_requires=[
        "numpy>=1.15.0",
        "cython>=0.29.0",
    ],
    extras_require={
        "test": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
        ],
        "viz": [
            "matplotlib>=3.0.0",
        ],
        "dev": [
            "pytest>=6.0.0", 
            "pytest-cov>=2.10.0",
            "matplotlib>=3.0.0",
            "scipy>=1.3.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Topic :: Scientific/Engineering :: Visualization",
    ],
    keywords="mesh remeshing bamg triangulation finite-element",
)