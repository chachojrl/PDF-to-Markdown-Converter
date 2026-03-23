"""
Setup script for PDF to Markdown Converter
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="pdf2md-converter",
    version="1.0.0",
    author="PDF2MD Team",
    description="A robust Python script that converts PDF files to Markdown format with comprehensive quality verification",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/pdf-2-md",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Text Processing :: Markup",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyMuPDF>=1.23.0",
        "pdfplumber>=0.10.0",
        "pdf2image>=1.16.0",
        "pytesseract>=0.3.10",
        "opencv-python>=4.8.0",
        "Pillow>=10.0.0",
        "python-markdown>=3.5.0",
        "beautifulsoup4>=4.12.0",
        "python-Levenshtein>=0.23.0",
        "click>=8.1.0",
        "tqdm>=4.66.0",
        "pyyaml>=6.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "flake8>=6.1.0",
            "mypy>=1.5.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "pdf2md=pdf2md:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config.yaml"],
    },
)

# Made with Bob
