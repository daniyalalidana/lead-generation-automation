"""
setup.py - Build script for C++ extensions
Compiles fast_email_extractor.cpp into a Python module

Build commands:
    python setup.py build_ext --inplace  # Development build
    python setup.py install                # System-wide install
    pip install -e .                        # Editable install
"""
from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext
import sys
import platform

class BuildExt(build_ext):
    """Custom build extension to add compiler flags"""
    
    def build_extensions(self):
        # Compiler-specific optimizations
        if self.compiler.compiler_type == 'unix':
            # GCC/Clang optimizations
            for ext in self.extensions:
                ext.extra_compile_args = [
                    '-O3',              # Maximum optimization
                    '-march=native',    # CPU-specific optimizations
                    '-std=c++17',       # C++17 standard
                    '-ffast-math',      # Fast math operations
                    '-funroll-loops',   # Loop unrolling
                ]
        elif self.compiler.compiler_type == 'msvc':
            # Microsoft Visual C++ optimizations
            for ext in self.extensions:
                ext.extra_compile_args = [
                    '/O2',              # Maximum optimization
                    '/std:c++17',       # C++17 standard
                    '/arch:AVX2',       # AVX2 instructions (if supported)
                ]
        
        build_ext.build_extensions(self)

# C++ extension module definition
ext_modules = [
    Extension(
        'fast_email_extractor',                    # Module name
        sources=['fast_email_extractor.cpp'],      # Source files
        include_dirs=[],                           # Additional include dirs
        language='c++',                            # Source language
        extra_compile_args=[],                     # Set by BuildExt
    ),
]

setup(
    name='lead-generation-tools',
    version='1.0.0',
    author='Senior Python Developer',
    description='High-performance lead generation with C++ acceleration',
    long_description=open('README.md').read() if __file__ else '',
    long_description_content_type='text/markdown',
    
    # Python package configuration
    packages=[''],
    python_requires='>=3.10',
    
    # C++ extension setup
    ext_modules=ext_modules,
    cmdclass={'build_ext': BuildExt},
    
    # Dependencies
    install_requires=[
        'pybind11>=2.11.0',
        'aiohttp>=3.9.0',
        'uvloop>=0.19.0',
        'lxml>=5.1.0',
        'orjson>=3.9.0',
        'pydantic>=2.5.0',
        'pandas>=2.1.0',
    ],
    
    # Build requirements
    setup_requires=[
        'pybind11>=2.11.0',
        'setuptools>=68.0.0',
        'wheel>=0.41.0',
    ],
    
    # Metadata
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Libraries',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: C++',
    ],
    
    # Entry points for CLI tools
    entry_points={
        'console_scripts': [
            'lead-gen=main:main',
        ],
    },
)
