"""
Build the BAMG extension. Package metadata lives in pyproject.toml.

The vendored BAMG sources (bamg/src) are compiled directly into the
extension, so no separate BAMG library build is needed.
"""

from glob import glob

from Cython.Build import cythonize
from setuptools import Extension, setup

extension = Extension(
    name="bamg_remesher._bamg",
    sources=["bamg_remesher/_bamg.pyx"] + sorted(glob("bamg/src/*.cpp")),
    include_dirs=["bamg_remesher", "bamg/include"],
    extra_compile_args=["-std=c++14", "-O3"],
    language="c++",
)

setup(
    ext_modules=cythonize(
        [extension],
        compiler_directives={
            "language_level": 3,
            "boundscheck": False,
            "wraparound": False,
        },
        build_dir="build",
    ),
)
