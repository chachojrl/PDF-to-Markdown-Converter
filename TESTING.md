# Testing Documentation - PDF to Markdown Converter

## Table of Contents

1. [Introduction](#introduction)
2. [Test Structure](#test-structure)
3. [Installation](#installation)
4. [Running Tests](#running-tests)
5. [Test Suites](#test-suites)
6. [Fixtures and Test Data](#fixtures-and-test-data)
7. [Understanding Test Results](#understanding-test-results)
8. [Coverage Reports](#coverage-reports)
9. [Troubleshooting](#troubleshooting)
10. [Contributing Tests](#contributing-tests)

---

## Introduction

This document provides comprehensive information about the testing infrastructure for the PDF to Markdown converter project. The test suite ensures code quality, reliability, and correctness across all components of the system.

### Purpose

The testing system serves to:
- Validate functionality of individual components (unit tests)
- Verify end-to-end conversion workflows (integration tests)
- Ensure quality and reliability of PDF to Markdown conversions
- Prevent regressions when making changes
- Document expected behavior through test cases

### Test Coverage

The test suite covers:
- **PDF Analysis**: Document type detection, metadata extraction, content analysis
- **Text Extraction**: Text extraction from various PDF types
- **OCR Processing**: Optical character recognition for scanned documents
- **Table Extraction**: Table detection and extraction
- **Image Extraction**: Image extraction and handling
- **Markdown Conversion**: Text, tables, and images to Markdown format
- **Quality Verification**: Conversion quality metrics and validation
- **Integration Workflows**: Complete end-to-end conversion pipelines

---

## Test Structure

```
tests/
├── conftest.py                    # Pytest configuration and shared fixtures
├── fixtures/
│   ├── generate_test_pdfs.py     # Script to generate test PDF files
│   ├── simple_text.pdf           # Generated: Simple text document
│   ├── with_tables.pdf           # Generated: Document with tables
│   ├── with_images.pdf           # Generated: Document with images
│   ├── scanned_document.pdf      # Generated: Scanned/image-based PDF
│   ├── mixed_content.pdf         # Generated: Mixed content types
│   ├── empty.pdf                 # Generated: Empty document
│   └── multipage.pdf             # Generated: Multi-page document
├── unit/
│   ├── test_pdf_analyzer.py      # Tests for PDF analysis module
│   ├── test_extractors.py        # Tests for all extractor modules
│   ├── test_converters.py        # Tests for Markdown converter
│   └── test_verifiers.py         # Tests for quality verifier
└── integration/
    └── test_integration.py        # End-to-end integration tests
```

---

## Installation

### 1. Install Development Dependencies

Install all testing dependencies from [`requirements-dev.txt`](requirements-dev.txt):

```bash
pip install -r requirements-dev.txt
```

This installs:
- **pytest**: Testing framework
- **pytest-cov**: Coverage reporting
- **pytest-mock**: Mocking utilities
- **reportlab**: PDF generation for fixtures
- **Pillow**: Image processing for test fixtures
- All production dependencies from [`requirements.txt`](requirements.txt)

### 2. System Dependencies

Ensure these system dependencies are installed:

#### Tesseract OCR (for OCR tests)

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download installer from: https://github.com/UB-Mannheim/tesseract/wiki

#### Verify Installation

```bash
# Check Tesseract
tesseract --version

# Check Python packages
pytest --version
```

---

## Running Tests

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with detailed output
pytest -vv
```

### Run Specific Test Suites

```bash
# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/

# Run specific test file
pytest tests/unit/test_pdf_analyzer.py

# Run specific test class
pytest tests/unit/test_pdf_analyzer.py::TestPDFAnalyzer

# Run specific test method
pytest tests/unit/test_pdf_analyzer.py::TestPDFAnalyzer::test_analyzer_initialization
```

### Run Tests by Markers

```bash
# Run only unit tests (using marker)
pytest -m unit

# Run only integration tests (using marker)
pytest -m integration

# Exclude slow tests
pytest -m "not slow"

# Run only tests requiring Tesseract
pytest -m requires_tesseract
```

### Run with Coverage

```bash
# Run tests with coverage report
pytest --cov=src --cov-report=html

# Run with terminal coverage report
pytest --cov=src --cov-report=term

# Run with both HTML and terminal reports
pytest --cov=src --cov-report=html --cov-report=term-missing

# Generate coverage badge
coverage-badge -o coverage.svg -f
```

### Parallel Execution

```bash
# Install pytest-xdist for parallel execution
pip install pytest-xdist

# Run tests in parallel (auto-detect CPU cores)
pytest -n auto

# Run with specific number of workers
pytest -n 4
```

---

## Test Suites

### Unit Tests

#### [`tests/unit/test_pdf_analyzer.py`](tests/unit/test_pdf_analyzer.py)

**Purpose**: Tests the PDF analysis module that determines document characteristics.

**Key Test Cases**:
- `test_analyzer_initialization`: Verifies proper initialization
- `test_context_manager`: Tests context manager protocol
- `test_analyze_simple_text_pdf`: Tests analysis of text-based PDFs
- `test_analyze_empty_pdf`: Tests handling of empty documents
- `test_analyze_multipage_pdf`: Tests multi-page document analysis
- `test_content_type_detection_*`: Tests content type classification
- `test_metadata_extraction`: Tests PDF metadata extraction
- `test_get_page_info`: Tests page-level information retrieval
- `test_needs_ocr_*`: Tests OCR requirement detection
- `test_get_processing_plan_*`: Tests processing plan generation
- `test_table_detection`: Tests table presence detection
- `test_image_detection`: Tests image presence detection

**What It Tests**:
- PDF document opening and closing
- Content type classification (text-based, scanned, mixed, empty)
- Page count and structure analysis
- Metadata extraction (title, author, etc.)
- OCR requirement determination
- Processing plan generation
- Table and image detection

#### [`tests/unit/test_extractors.py`](tests/unit/test_extractors.py)

**Purpose**: Tests all extraction modules (text, OCR, table, image).

**Test Classes**:

1. **TestTextExtractor**
   - Text extraction from pages and documents
   - Heading detection
   - List detection (ordered and unordered)
   - Block-to-text conversion
   - Page range extraction
   - Empty page handling

2. **TestOCRExtractor**
   - OCR initialization and configuration
   - Tesseract availability checking
   - Text extraction from scanned pages
   - Confidence threshold handling
   - Language configuration

3. **TestTableExtractor**
   - Table extraction from pages
   - Table data formatting
   - Multi-page table extraction

4. **TestImageExtractor**
   - Image extraction from pages
   - Image filtering (size thresholds)
   - Image format handling
   - Extraction enable/disable

5. **TestExtractorIntegration**
   - Mixed content extraction
   - Error handling
   - Edge cases

**What It Tests**:
- Text extraction with formatting preservation
- OCR processing for scanned documents
- Table detection and extraction
- Image extraction and filtering
- Extractor configuration and initialization
- Error handling for invalid inputs

#### [`tests/unit/test_converters.py`](tests/unit/test_converters.py)

**Purpose**: Tests Markdown conversion functionality.

**Key Test Cases**:
- `test_convert_simple_text`: Basic text to Markdown
- `test_convert_text_with_blocks`: Text with formatting blocks
- `test_is_list_item`: List item detection
- `test_format_list_item`: List formatting
- `test_is_heading`: Heading detection
- `test_determine_heading_level`: Heading level calculation
- `test_apply_inline_formatting`: Bold, italic formatting
- `test_convert_table_to_markdown`: Table conversion
- `test_convert_image_to_markdown`: Image reference creation
- `test_convert_page_to_markdown`: Complete page conversion
- `test_convert_document_to_markdown`: Full document conversion
- `test_convert_document_with_metadata`: Front matter generation

**What It Tests**:
- Text to Markdown conversion
- Heading detection and formatting
- List formatting (ordered and unordered)
- Inline formatting (bold, italic)
- Table conversion to Markdown format
- Image reference generation
- Document metadata (front matter)
- Multi-page document handling
- Special character handling
- Unicode support

#### [`tests/unit/test_verifiers.py`](tests/unit/test_verifiers.py)

**Purpose**: Tests quality verification and validation.

**Key Test Cases**:
- `test_strip_markdown`: Markdown syntax removal
- `test_normalize_text`: Text normalization
- `test_check_special_chars_*`: Special character preservation
- `test_verify_content`: Content comparison metrics
- `test_verify_structure`: Structure validation
- `test_calculate_similarity`: Similarity scoring
- `test_calculate_overall_score`: Overall quality score
- `test_determine_pass`: Pass/fail determination
- `test_add_warnings_and_errors`: Issue reporting
- `test_verify_conversion_complete`: Full verification workflow
- `test_save_report`: Report generation and saving

**What It Tests**:
- Markdown syntax stripping for comparison
- Text normalization and cleaning
- Character and word count differences
- Special character preservation
- Text similarity calculation
- Layout similarity calculation
- Structure validation (headings, lists, tables, images)
- Overall quality scoring
- Warning and error generation
- Report generation and persistence

### Integration Tests

#### [`tests/integration/test_integration.py`](tests/integration/test_integration.py)

**Purpose**: Tests complete end-to-end conversion workflows.

**Test Classes**:

1. **TestEndToEndConversion**
   - Complete conversion pipelines
   - Multi-page document handling
   - Mixed content processing
   - Empty document handling

2. **TestProcessingPlan**
   - Processing plan generation
   - Plan execution validation

3. **TestQualityVerification**
   - Quality verification in context
   - Report structure validation

4. **TestLargeDocuments** (marked as slow)
   - Performance testing
   - Large document handling

5. **TestErrorHandling**
   - Invalid input handling
   - Corrupted file handling
   - Edge case handling

**What It Tests**:
- Complete PDF → Markdown conversion workflow
- Integration between all components
- Processing plan generation and execution
- Quality verification in real scenarios
- Performance with larger documents
- Error handling and recovery
- Edge cases and boundary conditions

---

## Fixtures and Test Data

### Pytest Fixtures ([`tests/conftest.py`](tests/conftest.py))

#### PDF Fixtures
- `simple_text_pdf`: Simple text document
- `table_pdf`: Document with tables
- `image_pdf`: Document with images
- `scanned_pdf`: Scanned/image-based document
- `mixed_content_pdf`: Mixed content types
- `empty_pdf`: Empty document
- `multipage_pdf`: Multi-page document

#### Component Fixtures
- `text_extractor`: TextExtractor instance
- `ocr_extractor`: OCRExtractor instance
- `table_extractor`: TableExtractor instance
- `image_extractor`: ImageExtractor instance
- `markdown_converter`: MarkdownConverter instance
- `quality_verifier`: QualityVerifier instance

#### Configuration Fixtures
- `default_config`: Default configuration dictionary
- `config_loader`: ConfigLoader instance

#### Data Fixtures
- `sample_text_data`: Sample text extraction data
- `sample_table_data`: Sample table data
- `sample_image_data`: Sample image data
- `sample_markdown`: Sample Markdown content

#### Utility Fixtures
- `fixtures_dir`: Path to fixtures directory
- `temp_output_dir`: Temporary output directory

### Test PDF Generation

Test PDFs are automatically generated before running tests using [`tests/fixtures/generate_test_pdfs.py`](tests/fixtures/generate_test_pdfs.py).

**Manual Generation**:
```bash
cd tests/fixtures
python generate_test_pdfs.py
```

**Generated PDFs**:
1. **simple_text.pdf**: Basic text with headings, paragraphs, lists
2. **with_tables.pdf**: Multiple tables with different styles
3. **with_images.pdf**: Document containing images
4. **scanned_document.pdf**: Image-based PDF (for OCR testing)
5. **mixed_content.pdf**: Text, tables, and images combined
6. **empty.pdf**: Empty document
7. **multipage.pdf**: 3-page document

---

## Understanding Test Results

### Pytest Output

```bash
$ pytest -v

tests/unit/test_pdf_analyzer.py::TestPDFAnalyzer::test_analyzer_initialization PASSED [ 10%]
tests/unit/test_pdf_analyzer.py::TestPDFAnalyzer::test_analyze_simple_text_pdf PASSED [ 20%]
...
================================ 150 passed in 5.23s ================================
```

**Status Indicators**:
- `PASSED`: Test passed successfully ✓
- `FAILED`: Test failed ✗
- `SKIPPED`: Test was skipped (e.g., missing dependency)
- `ERROR`: Error during test setup/teardown
- `XFAIL`: Expected failure (known issue)

### Detailed Failure Output

When a test fails, pytest shows:
```
FAILED tests/unit/test_converters.py::TestMarkdownConverter::test_convert_table

    def test_convert_table(self):
>       assert result == expected
E       AssertionError: assert '| A | B |\n' == '| A | B | C |\n'
E         - | A | B | C |
E         + | A | B |
```

**Understanding Failures**:
- `>` indicates the failing line
- `E` shows the assertion error
- `-` shows expected value
- `+` shows actual value

### Skip Messages

```
SKIPPED [1] tests/unit/test_extractors.py:141: Tesseract not available
```

Tests may be skipped when:
- Optional dependencies are missing (e.g., Tesseract)
- Test fixtures are not available
- Tests are marked for specific conditions

---

## Coverage Reports

### Terminal Coverage Report

```bash
$ pytest --cov=src --cov-report=term-missing

---------- coverage: platform darwin, python 3.11.5 -----------
Name                                    Stmts   Miss  Cover   Missing
---------------------------------------------------------------------
src/__init__.py                             0      0   100%
src/pdf_analyzer.py                       156     12    92%   45-48, 89-92
src/extractors/text_extractor.py          98      5    95%   123-127
src/extractors/ocr_extractor.py           67      8    88%   78-85
src/converters/markdown_converter.py     145      7    95%   234-240
src/verifiers/quality_verifier.py        123      9    93%   156-164
---------------------------------------------------------------------
TOTAL                                     589     41    93%
```

**Understanding Coverage**:
- **Stmts**: Total statements in file
- **Miss**: Statements not covered by tests
- **Cover**: Coverage percentage
- **Missing**: Line numbers not covered

### HTML Coverage Report

```bash
pytest --cov=src --cov-report=html
```

Opens `htmlcov/index.html` in browser for interactive coverage exploration:
- Click files to see line-by-line coverage
- Red lines: Not covered
- Green lines: Covered
- Yellow lines: Partially covered (branches)

### Coverage Goals

- **Overall**: Aim for >90% coverage
- **Critical modules**: Aim for >95% coverage
- **New code**: Should have 100% coverage

---

## Troubleshooting

### Common Issues

#### 1. Tesseract Not Found

**Error**:
```
TesseractNotFoundError: tesseract is not installed or it's not in your PATH
```

**Solution**:
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Verify installation
tesseract --version
```

#### 2. Missing Test Fixtures

**Error**:
```
FileNotFoundError: [Errno 2] No such file or directory: '.../simple_text.pdf'
```

**Solution**:
```bash
cd tests/fixtures
python generate_test_pdfs.py
```

#### 3. Import Errors

**Error**:
```
ModuleNotFoundError: No module named 'src'
```

**Solution**:
```bash
# Ensure you're in project root
cd /path/to/PDF-2-MD

# Install in development mode
pip install -e .

# Or run tests with PYTHONPATH
PYTHONPATH=. pytest
```

#### 4. Dependency Conflicts

**Error**:
```
ImportError: cannot import name 'X' from 'Y'
```

**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements-dev.txt --force-reinstall

# Or use virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
```

#### 5. Permission Errors

**Error**:
```
PermissionError: [Errno 13] Permission denied: '/tmp/...'
```

**Solution**:
```bash
# Clean temporary files
rm -rf /tmp/pdf2md_test_*

# Check directory permissions
chmod 755 tests/fixtures
```

#### 6. Slow Tests

**Issue**: Tests take too long to run

**Solution**:
```bash
# Skip slow tests
pytest -m "not slow"

# Run in parallel
pip install pytest-xdist
pytest -n auto

# Run specific fast tests only
pytest tests/unit/
```

### Debugging Tests

#### Run with Debug Output

```bash
# Show print statements
pytest -s

# Show local variables on failure
pytest -l

# Enter debugger on failure
pytest --pdb

# Enter debugger at start of test
pytest --trace
```

#### Verbose Logging

```bash
# Show all log output
pytest --log-cli-level=DEBUG

# Show specific logger
pytest --log-cli-level=DEBUG --log-cli-format="%(levelname)s: %(message)s"
```

---

## Contributing Tests

### Writing New Tests

#### 1. Choose Test Location

- **Unit tests**: `tests/unit/test_<module>.py`
- **Integration tests**: `tests/integration/test_integration.py`

#### 2. Follow Naming Conventions

```python
class TestComponentName:
    """Test cases for ComponentName class."""
    
    def test_specific_functionality(self):
        """Test description of what is being tested."""
        # Arrange
        component = ComponentName()
        
        # Act
        result = component.method()
        
        # Assert
        assert result == expected
```

#### 3. Use Fixtures

```python
def test_with_fixture(self, text_extractor, simple_text_pdf):
    """Test using existing fixtures."""
    result = text_extractor.extract_from_pdf(str(simple_text_pdf))
    assert len(result) > 0
```

#### 4. Add Markers

```python
@pytest.mark.slow
def test_large_document(self):
    """Test marked as slow."""
    pass

@pytest.mark.requires_tesseract
def test_ocr_functionality(self):
    """Test requiring Tesseract."""
    pass
```

### Best Practices

1. **Test One Thing**: Each test should verify one specific behavior
2. **Use Descriptive Names**: Test names should describe what they test
3. **Arrange-Act-Assert**: Structure tests clearly
4. **Use Fixtures**: Reuse setup code via fixtures
5. **Test Edge Cases**: Include boundary conditions and error cases
6. **Keep Tests Fast**: Mock external dependencies when possible
7. **Document Tests**: Add docstrings explaining test purpose
8. **Avoid Test Interdependence**: Tests should run independently

### Example Test

```python
def test_convert_table_with_empty_cells(self, markdown_converter):
    """Test table conversion handles empty cells correctly."""
    # Arrange
    table_data = {
        'data': [
            ['Header 1', 'Header 2'],
            ['Value 1', ''],  # Empty cell
            ['', 'Value 2']   # Empty cell
        ],
        'num_cols': 2,
        'has_header': True
    }
    
    # Act
    result = markdown_converter.convert_table_to_markdown(table_data)
    
    # Assert
    assert '|' in result
    assert 'Header 1' in result
    assert 'Header 2' in result
    # Verify empty cells are handled
    assert result.count('||') == 0  # No adjacent pipes
```

### Running Your Tests

```bash
# Run your new test
pytest tests/unit/test_converters.py::TestMarkdownConverter::test_convert_table_with_empty_cells -v

# Run with coverage
pytest tests/unit/test_converters.py --cov=src.converters --cov-report=term-missing
```

---

## Additional Resources

### Pytest Documentation
- Official docs: https://docs.pytest.org/
- Fixtures: https://docs.pytest.org/en/stable/fixture.html
- Markers: https://docs.pytest.org/en/stable/mark.html

### Coverage Documentation
- Coverage.py: https://coverage.readthedocs.io/
- pytest-cov: https://pytest-cov.readthedocs.io/

### Project Documentation
- [README.md](README.md): Project overview
- [USAGE.md](USAGE.md): Usage instructions
- [DESIGN.md](DESIGN.md): Architecture and design

---

## Summary

This testing infrastructure provides comprehensive validation of the PDF to Markdown converter:

- **150+ test cases** covering all components
- **Unit tests** for individual modules
- **Integration tests** for end-to-end workflows
- **Automated fixture generation** for consistent test data
- **Coverage reporting** to track test completeness
- **Flexible execution** with markers and filters

Run tests regularly during development to catch issues early and maintain code quality.

---

*Made with Bob*