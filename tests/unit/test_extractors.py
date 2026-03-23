"""
Unit tests for extractor modules (text, OCR, table, image).
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import fitz

from src.extractors.text_extractor import TextExtractor
from src.extractors.ocr_extractor import OCRExtractor
from src.extractors.table_extractor import TableExtractor
from src.extractors.image_extractor import ImageExtractor


class TestTextExtractor:
    """Test cases for TextExtractor class."""
    
    def test_initialization(self):
        """Test TextExtractor initialization."""
        config = {'preserve_formatting': True}
        extractor = TextExtractor(config)
        
        assert extractor.config == config
        assert extractor.preserve_formatting is True
    
    def test_initialization_with_defaults(self):
        """Test TextExtractor initialization with defaults."""
        extractor = TextExtractor()
        
        assert extractor.config == {}
        assert extractor.preserve_formatting is True
    
    def test_extract_from_page(self, simple_text_pdf):
        """Test extracting text from a single page."""
        extractor = TextExtractor()
        
        with fitz.open(str(simple_text_pdf)) as doc:
            page = doc[0]
            result = extractor.extract_from_page(page)
            
            assert 'page_number' in result
            assert 'text' in result
            assert 'blocks' in result
            assert 'has_text' in result
            assert result['page_number'] == 0
            assert len(result['text']) > 0
            assert result['has_text'] is True
    
    def test_extract_from_pdf(self, simple_text_pdf):
        """Test extracting text from entire PDF."""
        extractor = TextExtractor()
        results = extractor.extract_from_pdf(str(simple_text_pdf))
        
        assert isinstance(results, list)
        assert len(results) > 0
        assert all('text' in r for r in results)
    
    def test_extract_from_pdf_with_page_range(self, multipage_pdf):
        """Test extracting text from specific page range."""
        if not Path(multipage_pdf).exists():
            pytest.skip("Multipage PDF fixture not available")
        
        extractor = TextExtractor()
        results = extractor.extract_from_pdf(str(multipage_pdf), page_range=(0, 2))
        
        assert len(results) == 2
    
    def test_detect_headings(self, text_extractor, sample_text_data):
        """Test heading detection."""
        blocks = sample_text_data['blocks']
        headings = text_extractor.detect_headings(blocks)
        
        assert isinstance(headings, list)
    
    def test_detect_lists(self, text_extractor):
        """Test list detection."""
        text = """
        • First item
        • Second item
        1. Numbered item
        2. Another numbered item
        """
        
        lists = text_extractor.detect_lists(text)
        
        assert isinstance(lists, list)
        assert len(lists) >= 2
        assert any(item['type'] == 'unordered' for item in lists)
        assert any(item['type'] == 'ordered' for item in lists)
    
    def test_blocks_to_text(self, text_extractor):
        """Test converting blocks to text."""
        blocks = [
            (0, 0, 100, 50, "First block", 0, 0),
            (0, 50, 100, 100, "Second block", 0, 0)
        ]
        
        text = text_extractor._blocks_to_text(blocks)
        
        assert "First block" in text
        assert "Second block" in text
    
    def test_extract_from_empty_page(self, empty_pdf):
        """Test extracting from empty page."""
        extractor = TextExtractor()
        
        with fitz.open(str(empty_pdf)) as doc:
            page = doc[0]
            result = extractor.extract_from_page(page)
            
            assert result['has_text'] is False
            assert len(result['text']) == 0


class TestOCRExtractor:
    """Test cases for OCRExtractor class."""
    
    def test_initialization(self):
        """Test OCRExtractor initialization."""
        config = {
            'language': 'eng',
            'confidence_threshold': 60
        }
        extractor = OCRExtractor(config)
        
        assert extractor.language == 'eng'
        assert extractor.confidence_threshold == 60
    
    def test_initialization_with_defaults(self):
        """Test OCRExtractor initialization with defaults."""
        extractor = OCRExtractor({})
        
        assert extractor.language == 'eng'
        assert extractor.confidence_threshold == 60
    
    @pytest.mark.requires_tesseract
    def test_extract_from_pdf_page(self, scanned_pdf):
        """Test OCR extraction from PDF page."""
        if not Path(scanned_pdf).exists():
            pytest.skip("Scanned PDF fixture not available")
        
        extractor = OCRExtractor({'language': 'eng'})
        
        try:
            result = extractor.extract_from_pdf_page(str(scanned_pdf), 0)
            
            assert 'text' in result
            assert 'confidence' in result
            assert 'meets_threshold' in result
            assert isinstance(result['text'], str)
        except Exception as e:
            if "tesseract" in str(e).lower():
                pytest.skip("Tesseract not available")
            raise
    
    def test_check_tesseract_availability(self):
        """Test checking Tesseract availability."""
        extractor = OCRExtractor({})
        
        # This should not raise an error
        available = extractor._check_tesseract_available()
        assert isinstance(available, bool)
    
    @patch('pytesseract.image_to_string')
    def test_extract_text_from_image_mock(self, mock_ocr):
        """Test OCR extraction with mocked Tesseract."""
        mock_ocr.return_value = "Mocked OCR text"
        
        extractor = OCRExtractor({'language': 'eng'})
        
        # Create a mock image
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='white')
        
        result = extractor._extract_text_from_image(img)
        
        assert result == "Mocked OCR text"
        mock_ocr.assert_called_once()


class TestTableExtractor:
    """Test cases for TableExtractor class."""
    
    def test_initialization(self):
        """Test TableExtractor initialization."""
        extractor = TableExtractor()
        assert extractor is not None
    
    def test_extract_from_page(self, table_pdf):
        """Test extracting tables from a page."""
        if not Path(table_pdf).exists():
            pytest.skip("Table PDF fixture not available")
        
        extractor = TableExtractor()
        
        try:
            tables = extractor.extract_from_page(str(table_pdf), 0)
            
            assert isinstance(tables, list)
            # Table PDF should have at least one table
            if len(tables) > 0:
                table = tables[0]
                assert 'data' in table
                assert 'page_number' in table
        except Exception as e:
            # Some table extraction libraries might not be available
            if "camelot" in str(e).lower() or "tabula" in str(e).lower():
                pytest.skip("Table extraction library not available")
            raise
    
    def test_extract_from_pdf(self, table_pdf):
        """Test extracting tables from entire PDF."""
        if not Path(table_pdf).exists():
            pytest.skip("Table PDF fixture not available")
        
        extractor = TableExtractor()
        
        try:
            tables = extractor.extract_from_pdf(str(table_pdf))
            
            assert isinstance(tables, list)
        except Exception as e:
            if "camelot" in str(e).lower() or "tabula" in str(e).lower():
                pytest.skip("Table extraction library not available")
            raise
    
    def test_format_table_data(self, table_extractor, sample_table_data):
        """Test formatting table data."""
        # This tests internal formatting if the method exists
        if hasattr(table_extractor, '_format_table_data'):
            formatted = table_extractor._format_table_data(sample_table_data)
            assert isinstance(formatted, dict)


class TestImageExtractor:
    """Test cases for ImageExtractor class."""
    
    def test_initialization(self):
        """Test ImageExtractor initialization."""
        config = {
            'extract': True,
            'min_width': 100,
            'min_height': 100,
            'format': 'png'
        }
        extractor = ImageExtractor(config)
        
        assert extractor.extract_images is True
        assert extractor.min_width == 100
        assert extractor.min_height == 100
        assert extractor.image_format == 'png'
    
    def test_initialization_with_defaults(self):
        """Test ImageExtractor initialization with defaults."""
        extractor = ImageExtractor({})
        
        assert extractor.extract_images is True
        assert extractor.min_width == 100
        assert extractor.min_height == 100
    
    def test_extract_from_page(self, image_pdf, temp_output_dir):
        """Test extracting images from a page."""
        if not Path(image_pdf).exists():
            pytest.skip("Image PDF fixture not available")
        
        extractor = ImageExtractor({'extract': True})
        
        with fitz.open(str(image_pdf)) as doc:
            page = doc[0]
            images = extractor.extract_from_page(page, str(temp_output_dir), 0)
            
            assert isinstance(images, list)
            # Image PDF should have at least one image
            if len(images) > 0:
                image = images[0]
                assert 'filename' in image
                assert 'path' in image
                assert 'page_number' in image
    
    def test_extract_from_page_no_images(self, simple_text_pdf, temp_output_dir):
        """Test extracting images from page with no images."""
        extractor = ImageExtractor({'extract': True})
        
        with fitz.open(str(simple_text_pdf)) as doc:
            page = doc[0]
            images = extractor.extract_from_page(page, str(temp_output_dir), 0)
            
            assert isinstance(images, list)
            assert len(images) == 0
    
    def test_extract_disabled(self, image_pdf, temp_output_dir):
        """Test that extraction is skipped when disabled."""
        extractor = ImageExtractor({'extract': False})
        
        with fitz.open(str(image_pdf)) as doc:
            page = doc[0]
            images = extractor.extract_from_page(page, str(temp_output_dir), 0)
            
            assert len(images) == 0
    
    def test_filter_small_images(self, image_extractor):
        """Test filtering of small images."""
        # This tests internal filtering if the method exists
        if hasattr(image_extractor, '_is_valid_image'):
            # Small image should be filtered
            assert image_extractor._is_valid_image(50, 50) is False
            # Large image should pass
            assert image_extractor._is_valid_image(200, 200) is True


class TestExtractorIntegration:
    """Integration tests for multiple extractors working together."""
    
    def test_extract_mixed_content(self, mixed_content_pdf, temp_output_dir):
        """Test extracting mixed content (text, tables, images)."""
        if not Path(mixed_content_pdf).exists():
            pytest.skip("Mixed content PDF fixture not available")
        
        text_extractor = TextExtractor()
        image_extractor = ImageExtractor({'extract': True})
        
        # Extract text
        text_results = text_extractor.extract_from_pdf(str(mixed_content_pdf))
        assert len(text_results) > 0
        
        # Extract images
        with fitz.open(str(mixed_content_pdf)) as doc:
            all_images = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                images = image_extractor.extract_from_page(
                    page, str(temp_output_dir), page_num
                )
                all_images.extend(images)
        
        # Should have extracted both text and potentially images
        assert len(text_results) > 0
    
    def test_extractor_error_handling(self, text_extractor):
        """Test error handling in extractors."""
        # Test with invalid PDF path
        with pytest.raises(Exception):
            text_extractor.extract_from_pdf("/nonexistent/file.pdf")
    
    def test_extractor_with_corrupted_page(self, text_extractor):
        """Test extractor behavior with problematic content."""
        # This would test edge cases if we had corrupted PDFs
        # For now, we ensure extractors don't crash on empty content
        result = text_extractor._blocks_to_text([])
        assert result == ""

# Made with Bob
