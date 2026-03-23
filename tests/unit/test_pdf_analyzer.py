"""
Unit tests for PDF analyzer module.
"""

import pytest
from pathlib import Path
from src.pdf_analyzer import PDFAnalyzer, ContentType


class TestPDFAnalyzer:
    """Test cases for PDFAnalyzer class."""
    
    def test_analyzer_initialization(self, simple_text_pdf):
        """Test PDFAnalyzer initialization."""
        analyzer = PDFAnalyzer(str(simple_text_pdf))
        assert analyzer.pdf_path == str(simple_text_pdf)
        assert analyzer.doc is None
        assert analyzer.analysis_result is None
    
    def test_context_manager(self, simple_text_pdf):
        """Test PDFAnalyzer as context manager."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            assert analyzer.doc is not None
        # After context, doc should be closed
        assert analyzer.doc is None or analyzer.doc.is_closed
    
    def test_analyze_simple_text_pdf(self, simple_text_pdf):
        """Test analysis of simple text PDF."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            result = analyzer.analyze()
            
            assert result is not None
            assert 'pdf_path' in result
            assert 'page_count' in result
            assert 'content_type' in result
            assert result['page_count'] > 0
            assert result['content_type'] in [ct.value for ct in ContentType]
    
    def test_analyze_empty_pdf(self, empty_pdf):
        """Test analysis of empty PDF."""
        with PDFAnalyzer(str(empty_pdf)) as analyzer:
            result = analyzer.analyze()
            
            assert result['page_count'] >= 1
            assert result['total_text_length'] == 0
    
    def test_analyze_multipage_pdf(self, multipage_pdf):
        """Test analysis of multi-page PDF."""
        with PDFAnalyzer(str(multipage_pdf)) as analyzer:
            result = analyzer.analyze()
            
            assert result['page_count'] >= 3
            assert len(result['page_types']) == result['page_count']
    
    def test_content_type_detection_text_based(self, simple_text_pdf):
        """Test content type detection for text-based PDF."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            result = analyzer.analyze()
            
            # Simple text PDF should be detected as text-based
            assert result['content_type'] == ContentType.TEXT_BASED.value
            assert result['text_pages'] > 0
    
    def test_content_type_detection_scanned(self, scanned_pdf):
        """Test content type detection for scanned PDF."""
        if not Path(scanned_pdf).exists():
            pytest.skip("Scanned PDF fixture not available")
        
        with PDFAnalyzer(str(scanned_pdf)) as analyzer:
            result = analyzer.analyze()
            
            # Scanned PDF should have minimal text
            assert result['total_text_length'] < 100
    
    def test_metadata_extraction(self, simple_text_pdf):
        """Test PDF metadata extraction."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            result = analyzer.analyze()
            
            assert 'metadata' in result
            metadata = result['metadata']
            assert isinstance(metadata, dict)
            # Metadata keys should exist even if empty
            assert 'title' in metadata
            assert 'author' in metadata
    
    def test_get_page_info(self, simple_text_pdf):
        """Test getting page information."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analyzer.analyze()
            page_info = analyzer.get_page_info(0)
            
            assert 'page_number' in page_info
            assert 'text_length' in page_info
            assert 'image_count' in page_info
            assert 'width' in page_info
            assert 'height' in page_info
            assert page_info['page_number'] == 0
    
    def test_get_page_info_invalid_page(self, simple_text_pdf):
        """Test getting page info with invalid page number."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analyzer.analyze()
            
            with pytest.raises(ValueError):
                analyzer.get_page_info(-1)
            
            with pytest.raises(ValueError):
                analyzer.get_page_info(999)
    
    def test_needs_ocr_text_based(self, simple_text_pdf):
        """Test OCR need detection for text-based PDF."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analyzer.analyze()
            needs_ocr = analyzer.needs_ocr()
            
            # Text-based PDF should not need OCR
            assert needs_ocr is False
    
    def test_needs_ocr_scanned(self, scanned_pdf):
        """Test OCR need detection for scanned PDF."""
        if not Path(scanned_pdf).exists():
            pytest.skip("Scanned PDF fixture not available")
        
        with PDFAnalyzer(str(scanned_pdf)) as analyzer:
            analyzer.analyze()
            needs_ocr = analyzer.needs_ocr()
            
            # Scanned PDF should need OCR
            assert needs_ocr is True
    
    def test_get_processing_plan_text_based(self, simple_text_pdf):
        """Test processing plan generation for text-based PDF."""
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            assert 'use_text_extraction' in plan
            assert 'use_ocr' in plan
            assert 'extract_images' in plan
            assert 'extract_tables' in plan
            assert 'estimated_time' in plan
            
            # Text-based PDF should use text extraction
            assert plan['use_text_extraction'] is True
    
    def test_get_processing_plan_with_tables(self, table_pdf):
        """Test processing plan for PDF with tables."""
        if not Path(table_pdf).exists():
            pytest.skip("Table PDF fixture not available")
        
        with PDFAnalyzer(str(table_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            # Should detect tables
            assert plan['extract_tables'] is True
    
    def test_get_processing_plan_with_images(self, image_pdf):
        """Test processing plan for PDF with images."""
        if not Path(image_pdf).exists():
            pytest.skip("Image PDF fixture not available")
        
        with PDFAnalyzer(str(image_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            # Should detect images
            assert plan['extract_images'] is True
    
    def test_estimate_processing_time(self, multipage_pdf):
        """Test processing time estimation."""
        with PDFAnalyzer(str(multipage_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            estimated_time = plan['estimated_time']
            assert isinstance(estimated_time, str)
            assert len(estimated_time) > 0
    
    def test_analyze_without_context_manager_raises_error(self, simple_text_pdf):
        """Test that analyze raises error without context manager."""
        analyzer = PDFAnalyzer(str(simple_text_pdf))
        
        with pytest.raises(RuntimeError):
            analyzer.analyze()
    
    def test_table_detection(self, table_pdf):
        """Test table detection in PDF."""
        if not Path(table_pdf).exists():
            pytest.skip("Table PDF fixture not available")
        
        with PDFAnalyzer(str(table_pdf)) as analyzer:
            result = analyzer.analyze()
            
            # Should detect tables
            assert result['has_tables'] is True
    
    def test_image_detection(self, image_pdf):
        """Test image detection in PDF."""
        if not Path(image_pdf).exists():
            pytest.skip("Image PDF fixture not available")
        
        with PDFAnalyzer(str(image_pdf)) as analyzer:
            result = analyzer.analyze()
            
            # Should detect images
            assert result['has_images'] is True
    
    def test_mixed_content_detection(self, mixed_content_pdf):
        """Test detection of mixed content PDF."""
        if not Path(mixed_content_pdf).exists():
            pytest.skip("Mixed content PDF fixture not available")
        
        with PDFAnalyzer(str(mixed_content_pdf)) as analyzer:
            result = analyzer.analyze()
            
            # Should detect multiple content types
            assert result['has_images'] or result['has_tables']
            assert result['total_text_length'] > 0


class TestContentType:
    """Test cases for ContentType enum."""
    
    def test_content_type_values(self):
        """Test ContentType enum values."""
        assert ContentType.TEXT_BASED.value == "text_based"
        assert ContentType.SCANNED.value == "scanned"
        assert ContentType.MIXED.value == "mixed"
        assert ContentType.EMPTY.value == "empty"
    
    def test_content_type_members(self):
        """Test ContentType enum members."""
        types = [ct.value for ct in ContentType]
        assert "text_based" in types
        assert "scanned" in types
        assert "mixed" in types
        assert "empty" in types

# Made with Bob
