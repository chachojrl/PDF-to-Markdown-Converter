"""
Pytest configuration and shared fixtures for PDF-2-MD tests.
"""

import pytest
import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.config_loader import ConfigLoader
from src.pdf_analyzer import PDFAnalyzer
from src.extractors.text_extractor import TextExtractor
from src.extractors.ocr_extractor import OCRExtractor
from src.extractors.table_extractor import TableExtractor
from src.extractors.image_extractor import ImageExtractor
from src.converters.markdown_converter import MarkdownConverter
from src.verifiers.quality_verifier import QualityVerifier


# Fixtures directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session", autouse=True)
def generate_test_pdfs():
    """Generate test PDF fixtures before running tests."""
    generator_script = FIXTURES_DIR / "generate_test_pdfs.py"
    
    if generator_script.exists():
        import subprocess
        result = subprocess.run(
            [sys.executable, str(generator_script)],
            cwd=str(FIXTURES_DIR),
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"Warning: Failed to generate test PDFs: {result.stderr}")
    
    yield
    
    # Cleanup generated images after tests
    for img_file in FIXTURES_DIR.glob("*.png"):
        if img_file.name.startswith("test_") or img_file.name.startswith("scanned_"):
            try:
                img_file.unlink()
            except Exception:
                pass


@pytest.fixture
def fixtures_dir():
    """Return path to fixtures directory."""
    return FIXTURES_DIR


@pytest.fixture
def simple_text_pdf(fixtures_dir):
    """Path to simple text PDF fixture."""
    return fixtures_dir / "simple_text.pdf"


@pytest.fixture
def table_pdf(fixtures_dir):
    """Path to PDF with tables fixture."""
    return fixtures_dir / "with_tables.pdf"


@pytest.fixture
def image_pdf(fixtures_dir):
    """Path to PDF with images fixture."""
    return fixtures_dir / "with_images.pdf"


@pytest.fixture
def scanned_pdf(fixtures_dir):
    """Path to scanned PDF fixture."""
    return fixtures_dir / "scanned_document.pdf"


@pytest.fixture
def mixed_content_pdf(fixtures_dir):
    """Path to mixed content PDF fixture."""
    return fixtures_dir / "mixed_content.pdf"


@pytest.fixture
def empty_pdf(fixtures_dir):
    """Path to empty PDF fixture."""
    return fixtures_dir / "empty.pdf"


@pytest.fixture
def multipage_pdf(fixtures_dir):
    """Path to multipage PDF fixture."""
    return fixtures_dir / "multipage.pdf"


@pytest.fixture
def temp_output_dir():
    """Create a temporary output directory for tests."""
    temp_dir = tempfile.mkdtemp(prefix="pdf2md_test_")
    yield Path(temp_dir)
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def default_config():
    """Return default configuration dictionary."""
    return {
        'pdf': {
            'dpi': 300,
            'image_format': 'png'
        },
        'ocr': {
            'enabled': True,
            'language': 'eng',
            'confidence_threshold': 60
        },
        'images': {
            'extract': True,
            'min_width': 100,
            'min_height': 100,
            'format': 'png'
        },
        'markdown': {
            'heading_detection': 'font_size',
            'preserve_formatting': True,
            'table_format': 'github'
        },
        'verification': {
            'enabled': True,
            'thresholds': {
                'character_diff_percent': 5.0,
                'word_diff_percent': 3.0,
                'text_similarity_min': 85.0,
                'layout_similarity_min': 80.0
            }
        },
        'logging': {
            'level': 'INFO',
            'file': 'logs/pdf2md.log',
            'console': True
        },
        'output': {
            'markdown_subdir': 'markdown',
            'images_subdir': 'images',
            'reports_subdir': 'reports'
        }
    }


@pytest.fixture
def config_loader(default_config, tmp_path):
    """Create a ConfigLoader instance with test configuration."""
    config_file = tmp_path / "test_config.yaml"
    
    import yaml
    with open(config_file, 'w') as f:
        yaml.dump(default_config, f)
    
    return ConfigLoader(str(config_file))


@pytest.fixture
def text_extractor(default_config):
    """Create a TextExtractor instance."""
    return TextExtractor(default_config['markdown'])


@pytest.fixture
def ocr_extractor(default_config):
    """Create an OCRExtractor instance."""
    return OCRExtractor(default_config['ocr'])


@pytest.fixture
def table_extractor():
    """Create a TableExtractor instance."""
    return TableExtractor()


@pytest.fixture
def image_extractor(default_config):
    """Create an ImageExtractor instance."""
    return ImageExtractor(default_config['images'])


@pytest.fixture
def markdown_converter(default_config):
    """Create a MarkdownConverter instance."""
    return MarkdownConverter(default_config['markdown'])


@pytest.fixture
def quality_verifier(default_config):
    """Create a QualityVerifier instance."""
    return QualityVerifier(default_config['verification'])


@pytest.fixture
def sample_text_data():
    """Sample text extraction data for testing."""
    return {
        'page_number': 0,
        'text': 'Sample text content\nWith multiple lines\nAnd paragraphs',
        'blocks': [
            {
                'type': 'text',
                'bbox': [0, 0, 100, 50],
                'lines': [
                    {
                        'text': 'Sample text content',
                        'spans': [
                            {
                                'text': 'Sample text content',
                                'font': 'Helvetica',
                                'size': 12,
                                'flags': 0,
                                'color': 0
                            }
                        ]
                    }
                ]
            }
        ],
        'width': 612,
        'height': 792,
        'has_text': True
    }


@pytest.fixture
def sample_table_data():
    """Sample table data for testing."""
    return {
        'page_number': 0,
        'data': [
            ['Header 1', 'Header 2', 'Header 3'],
            ['Row 1 Col 1', 'Row 1 Col 2', 'Row 1 Col 3'],
            ['Row 2 Col 1', 'Row 2 Col 2', 'Row 2 Col 3']
        ],
        'num_cols': 3,
        'num_rows': 3,
        'has_header': True
    }


@pytest.fixture
def sample_image_data(temp_output_dir):
    """Sample image data for testing."""
    return {
        'page_number': 0,
        'filename': 'test_image_p0_0.png',
        'path': str(temp_output_dir / 'test_image_p0_0.png'),
        'width': 200,
        'height': 200
    }


@pytest.fixture
def sample_markdown():
    """Sample Markdown content for testing."""
    return """# Test Document

## Introduction

This is a test document with various elements.

## Features

- Feature one
- Feature two
- Feature three

## Data Table

| Column 1 | Column 2 | Column 3 |
| -------- | -------- | -------- |
| Data 1   | Data 2   | Data 3   |

## Conclusion

This is the conclusion.
"""


@pytest.fixture
def mock_pdf_analyzer(mocker, simple_text_pdf):
    """Create a mock PDFAnalyzer for testing."""
    mock = mocker.Mock(spec=PDFAnalyzer)
    mock.pdf_path = str(simple_text_pdf)
    mock.analyze.return_value = {
        'pdf_path': str(simple_text_pdf),
        'page_count': 1,
        'content_type': 'text_based',
        'text_pages': 1,
        'scanned_pages': 0,
        'has_images': False,
        'has_tables': False,
        'total_text_length': 500,
        'page_types': ['text_based'],
        'metadata': {
            'title': 'Test Document',
            'author': 'Test Author'
        }
    }
    return mock


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "requires_tesseract: marks tests that require Tesseract OCR"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically."""
    for item in items:
        # Add unit marker to tests in unit directory
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        
        # Add integration marker to tests in integration directory
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)

# Made with Bob
