# 📄 PDF to Markdown Converter

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-active-success)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)

A robust and intelligent Python tool that converts PDF files to Markdown format with comprehensive quality verification, OCR support, and advanced table extraction.

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Documentation](#-documentation) • [Contributing](#-contributing)

</div>

---

## ✨ Features

<table>
<tr>
<td>

### 🎯 Core Capabilities
- **Multi-format Support**: Text-based, scanned, and mixed content PDFs
- **Intelligent OCR**: Automatic text extraction from scanned documents
- **Table Preservation**: Maintains table structure in Markdown format
- **Image Handling**: Extracts and processes images with OCR

</td>
<td>

### 🔍 Quality & Verification
- **Quality Verification**: Comprehensive similarity scoring
- **Detailed Reporting**: JSON reports with conversion metrics
- **Configurable**: YAML-based configuration system
- **CLI Interface**: Easy-to-use command-line tool

</td>
</tr>
</table>

### 🚀 What Makes It Special

- ⚡ **Fast Processing**: Optimized for speed with parallel processing capabilities
- 🎨 **Layout Preservation**: Maintains document structure and formatting
- 📊 **Advanced Tables**: Handles complex table layouts with precision
- 🌍 **Multi-language**: Supports 100+ languages via Tesseract OCR
- 📈 **Quality Metrics**: Built-in verification with detailed scoring
- 🔧 **Highly Configurable**: Customize every aspect of the conversion

---

## 📋 Table of Contents

- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage Examples](#-usage-examples)
- [Configuration](#-configuration)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Quality Metrics](#-quality-metrics)
- [Troubleshooting](#-troubleshooting)
- [Development](#-development)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔧 Prerequisites

### System Dependencies

**Required:**
- Python 3.8 or higher
- Tesseract OCR
- Poppler utils

### Installation Instructions

<details>
<summary><b>macOS</b></summary>

```bash
brew install tesseract poppler
```
</details>

<details>
<summary><b>Ubuntu/Debian</b></summary>

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr poppler-utils
```
</details>

<details>
<summary><b>Windows</b></summary>

1. Download and install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
2. Download and install [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases)
3. Add both to your system PATH
</details>

---

## 📦 Installation

### Option 1: Clone from GitHub

```bash
# Clone the repository
git clone https://github.com/yourusername/pdf-2-md.git
cd pdf-2-md

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option 2: Install as Package

```bash
pip install -e .
```

---

## 🚀 Quick Start

### Basic Conversion

```bash
# Convert a PDF to Markdown
python pdf2md.py document.pdf
```

Output will be saved to:
- Markdown: `output/markdown/document.md`
- Images: `output/images/`
- Report: `output/reports/document_report.json`

### With Options

```bash
# Convert with custom output and verbose logging
python pdf2md.py document.pdf -o ./my_output --verbose
```

---

## 💡 Usage Examples

### 📄 Process Specific Pages

```bash
# Convert only pages 1-10, 15, and 20-25
python pdf2md.py document.pdf --pages "1-10,15,20-25"
```

### ⚡ Fast Mode (Text-only PDFs)

```bash
# Disable OCR for faster processing
python pdf2md.py document.pdf --no-ocr
```

### 🖼️ Skip Image Extraction

```bash
# Convert without extracting images
python pdf2md.py document.pdf --no-images
```

### 📊 Generate Detailed Report

```bash
# Create comprehensive verification report
python pdf2md.py document.pdf --report
```

### 🌍 Multi-language OCR

```bash
# Process Spanish document
python pdf2md.py documento.pdf --language spa

# Process with multiple languages
python pdf2md.py document.pdf --language eng+fra+deu
```

### ⚙️ Custom Configuration

```bash
# Use custom config file
python pdf2md.py document.pdf -c custom_config.yaml --verbose
```

---

## 🎛️ Configuration

Create a `config.yaml` file to customize behavior:

```yaml
# PDF Processing
pdf:
  dpi: 300                    # Image resolution for OCR
  max_pages: 1000             # Maximum pages to process

# OCR Settings
ocr:
  language: "eng"             # Language code (eng, spa, fra, etc.)
  confidence_threshold: 60    # Minimum confidence score
  preprocessing:
    denoise: true             # Remove noise from images
    deskew: true              # Correct skewed text
    contrast_enhancement: true # Improve image contrast

# Image Handling
images:
  extract: true               # Extract images from PDF
  max_width: 1200             # Maximum image width
  max_height: 1200            # Maximum image height
  format: "png"               # Output format (png, jpg)
  quality: 85                 # JPEG quality (1-100)

# Verification
verification:
  enabled: true               # Enable quality verification
  thresholds:
    character_diff_percent: 5.0      # Max character count difference
    word_diff_percent: 3.0           # Max word count difference
    text_similarity_min: 85.0        # Min text similarity score
    layout_similarity_min: 80.0      # Min layout similarity score
```

📖 See [DESIGN.md](DESIGN.md) for complete configuration options.

---

## 📁 Project Structure

```
pdf-2-md/
├── 📄 pdf2md.py                    # Main CLI entry point
├── 📂 src/
│   ├── pdf_analyzer.py             # PDF content analysis
│   ├── 📂 extractors/              # Content extraction modules
│   │   ├── text_extractor.py       # Text extraction
│   │   ├── ocr_extractor.py        # OCR processing
│   │   ├── table_extractor.py      # Table extraction
│   │   └── image_extractor.py      # Image extraction
│   ├── 📂 converters/              # Markdown conversion
│   │   └── markdown_converter.py   # MD conversion logic
│   ├── 📂 verifiers/               # Quality verification
│   │   └── quality_verifier.py     # Verification engine
│   └── 📂 utils/                   # Utility modules
│       ├── config_loader.py        # Configuration management
│       ├── file_handler.py         # File operations
│       ├── logger.py               # Logging system
│       └── packager.py             # Output packaging
├── 📂 tests/                       # Test suite
│   ├── unit/                       # Unit tests
│   ├── integration/                # Integration tests
│   └── fixtures/                   # Test fixtures
├── 📂 output/                      # Default output directory
├── 📄 requirements.txt             # Python dependencies
├── 📄 requirements-dev.txt         # Development dependencies
├── 📄 config.yaml                  # Default configuration
├── 📄 setup.py                     # Package setup
├── 📄 DESIGN.md                    # Technical design document
├── 📄 USAGE.md                     # Detailed usage guide
├── 📄 TESTING.md                   # Testing documentation
├── 📄 CONTRIBUTING.md              # Contribution guidelines
├── 📄 CHANGELOG.md                 # Version history
└── 📄 LICENSE                      # MIT License
```

---

## 🔄 How It Works

### 1️⃣ PDF Analysis
The script analyzes the PDF to determine content type:
- **Text-based pages**: Selectable text content
- **Scanned pages**: Images requiring OCR
- **Mixed content**: Combination of both

### 2️⃣ Content Extraction
Based on the analysis:
- **Text extraction**: Uses PyMuPDF for fast, accurate text extraction
- **OCR processing**: Converts pages to images and applies Tesseract OCR
- **Table extraction**: Uses pdfplumber for precise table detection
- **Image extraction**: Saves images and performs OCR on image-based text

### 3️⃣ Markdown Conversion
Converts extracted content to Markdown:
- Headings (detected by font size and style)
- Paragraphs with proper spacing
- Lists (bulleted and numbered)
- Tables (GitHub-flavored Markdown)
- Images with references
- Text formatting (bold, italic, code)

### 4️⃣ Quality Verification
Comprehensive verification includes:
- **Content verification**: Character/word count comparison
- **Structure verification**: Heading, list, table validation
- **Similarity scoring**: Text and layout similarity metrics
- **Detailed reporting**: JSON report with all metrics

---

## 📊 Quality Metrics

The verification system checks multiple aspects:

| Metric | Threshold | Description |
|--------|-----------|-------------|
| 📝 Character Count | ±5% | Difference in character count |
| 📖 Word Count | ±3% | Difference in word count |
| 🔤 Text Similarity | >85% | Levenshtein similarity score |
| 📐 Layout Similarity | >80% | Structural element matching |
| 📌 Heading Count | Exact ±1 | Number of headings |
| 📊 Table Count | Exact | Number of tables |
| 🖼️ Image Count | Exact | Number of images |

### Sample Verification Report

```json
{
  "pdf_file": "document.pdf",
  "markdown_file": "document.md",
  "overall_score": 92.5,
  "passed": true,
  "metrics": {
    "content": {
      "character_count_diff": 2.3,
      "word_count_diff": 1.8
    },
    "structure": {
      "heading_count_match": true,
      "table_count_match": true
    },
    "similarity": {
      "text_similarity": 89.7,
      "layout_similarity": 95.2
    }
  }
}
```

---

## ✅ Supported PDF Types

- ✅ Text-based PDFs (documents, reports, articles)
- ✅ Scanned PDFs (requires OCR)
- ✅ PDFs with tables and structured data
- ✅ PDFs with images and figures
- ✅ Multi-column layouts
- ✅ Mixed content (text + scanned pages)
- ✅ Password-protected PDFs (with password)
- ✅ Large documents (1000+ pages)

---

## ⚡ Performance

Expected processing times:

| PDF Type | Processing Time | Memory Usage |
|----------|----------------|--------------|
| Text-based | ~1-2 sec/page | ~100-200 MB |
| Scanned (OCR) | ~5-10 sec/page | ~300-500 MB |
| Complex layouts | ~3-5 sec/page | ~200-400 MB |

**Optimization Tips:**
- Use `--no-ocr` for text-only PDFs
- Process specific page ranges for large documents
- Adjust DPI settings based on quality needs
- Use batch processing for multiple files

---

## 🔧 Troubleshooting

<details>
<summary><b>OCR not working</b></summary>

**Solution:**
```bash
# Check Tesseract installation
tesseract --version

# List available languages
tesseract --list-langs

# Install additional languages (macOS)
brew install tesseract-lang

# Install additional languages (Ubuntu)
sudo apt-get install tesseract-ocr-spa tesseract-ocr-fra
```
</details>

<details>
<summary><b>pdf2image errors</b></summary>

**Solution:**
```bash
# Check Poppler installation
pdftoppm -v

# On Windows, add Poppler bin directory to PATH
# On macOS: brew install poppler
# On Ubuntu: sudo apt-get install poppler-utils
```
</details>

<details>
<summary><b>Low quality conversions</b></summary>

**Solution:**
- Increase DPI: `python pdf2md.py document.pdf --dpi 600`
- Enable preprocessing in `config.yaml`
- Check verification report for specific issues
- Use `--verbose` to see detailed processing logs
</details>

<details>
<summary><b>Memory issues with large PDFs</b></summary>

**Solution:**
- Process specific page ranges: `--pages "1-50"`
- Reduce image resolution in `config.yaml`
- Close other applications
- Use batch processing for multiple files
</details>

---

## 👨‍💻 Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_pdf_analyzer.py

# Run with verbose output
pytest tests/ -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint
flake8 src/ tests/

# Type checking
mypy src/

# Sort imports
isort src/ tests/
```

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run pre-commit checks
pre-commit run --all-files
```

---

## 📚 Documentation

- **[DESIGN.md](DESIGN.md)**: Technical architecture and design decisions
- **[USAGE.md](USAGE.md)**: Detailed usage guide with advanced examples
- **[TESTING.md](TESTING.md)**: Testing strategy and guidelines
- **[CONTRIBUTING.md](CONTRIBUTING.md)**: How to contribute to the project
- **[CHANGELOG.md](CHANGELOG.md)**: Version history and changes

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details on:

- 🐛 Reporting bugs
- 💡 Suggesting enhancements
- 🔧 Code contribution guidelines
- 📝 Documentation improvements
- ✅ Testing requirements

### Quick Contribution Guide

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

```
MIT License

Copyright (c) 2026 Jaime Rodriguez Lara

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

## 🙏 Acknowledgments

This project is built with amazing open-source tools:

- **[PyMuPDF](https://pymupdf.readthedocs.io/)** - Fast PDF parsing and text extraction
- **[Tesseract OCR](https://github.com/tesseract-ocr/tesseract)** - Powerful OCR engine
- **[pdfplumber](https://github.com/jsvine/pdfplumber)** - Advanced table extraction
- **[pdf2image](https://github.com/Belval/pdf2image)** - PDF to image conversion
- **[OpenCV](https://opencv.org/)** - Image preprocessing
- **[Click](https://click.palletsprojects.com/)** - CLI framework

Special thanks to all contributors and the open-source community! 🎉

---

## 🗺️ Roadmap

### ✅ Phase 1 (Current - v1.0.0)
- ✅ Core PDF to Markdown conversion
- ✅ OCR support with Tesseract
- ✅ Quality verification system
- ✅ CLI interface
- ✅ Comprehensive testing

### 🚧 Phase 2 (Planned - v2.0.0)
- [ ] Batch processing support
- [ ] Web interface (Flask/FastAPI)
- [ ] Additional export formats (HTML, DOCX, reStructuredText)
- [ ] Cloud storage integration (S3, Google Drive)
- [ ] Watch mode for automatic processing
- [ ] Docker containerization

### 🔮 Phase 3 (Future - v3.0.0)
- [ ] Machine learning for layout detection
- [ ] Form recognition and extraction
- [ ] RESTful API
- [ ] Plugin system for extensibility
- [ ] GUI application (Electron/PyQt)
- [ ] Real-time collaboration features

---

## 📞 Support

- 🐛 **Bug Reports**: [Open an issue](https://github.com/yourusername/pdf-2-md/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/pdf-2-md/discussions)
- 📧 **Email**: your.email@example.com
- 📖 **Documentation**: [Wiki](https://github.com/yourusername/pdf-2-md/wiki)

---

<div align="center">

**Made with ❤️ by [Jaime Rodriguez Lara](https://github.com/yourusername)**

⭐ Star this repo if you find it helpful!

[Report Bug](https://github.com/yourusername/pdf-2-md/issues) • [Request Feature](https://github.com/yourusername/pdf-2-md/issues) • [Documentation](https://github.com/yourusername/pdf-2-md/wiki)

</div>