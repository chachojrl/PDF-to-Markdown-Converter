"""
Integration tests for end-to-end PDF to Markdown conversion.
"""

import pytest
from pathlib import Path
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.pdf_analyzer import PDFAnalyzer
from src.extractors.text_extractor import TextExtractor
from src.extractors.image_extractor import ImageExtractor
from src.converters.markdown_converter import MarkdownConverter
from src.verifiers.quality_verifier import QualityVerifier


@pytest.mark.integration
class TestEndToEndConversion:
    """End-to-end integration tests for PDF conversion."""
    
    def test_simple_text_pdf_conversion(self, simple_text_pdf, temp_output_dir, default_config):
        """Test complete conversion of simple text PDF."""
        if not Path(simple_text_pdf).exists():
            pytest.skip("Simple text PDF fixture not available")
        
        # Phase 1: Analyze
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analysis = analyzer.analyze()
            assert analysis['page_count'] > 0
        
        # Phase 2: Extract
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(simple_text_pdf))
        assert len(pages_data) > 0
        
        # Phase 3: Convert
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        assert len(markdown) > 0
        
        # Phase 4: Verify
        pdf_text = ''.join(p['text'] for p in pages_data)
        verifier = QualityVerifier(default_config['verification'])
        
        md_path = temp_output_dir / "output.md"
        report = verifier.verify_conversion(
            str(simple_text_pdf),
            str(md_path),
            pdf_text,
            markdown
        )
        
        assert report['overall_score'] > 0
        assert 'passed' in report
    
    def test_multipage_pdf_conversion(self, multipage_pdf, temp_output_dir, default_config):
        """Test conversion of multi-page PDF."""
        if not Path(multipage_pdf).exists():
            pytest.skip("Multipage PDF fixture not available")
        
        # Analyze
        with PDFAnalyzer(str(multipage_pdf)) as analyzer:
            analysis = analyzer.analyze()
            page_count = analysis['page_count']
            assert page_count >= 3
        
        # Extract
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(multipage_pdf))
        assert len(pages_data) == page_count
        
        # Convert
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        # Should have page markers for each page
        assert markdown.count('<!-- Page') >= page_count
    
    def test_pdf_with_images_conversion(self, image_pdf, temp_output_dir, default_config):
        """Test conversion of PDF with images."""
        if not Path(image_pdf).exists():
            pytest.skip("Image PDF fixture not available")
        
        # Analyze
        with PDFAnalyzer(str(image_pdf)) as analyzer:
            analysis = analyzer.analyze()
            assert analysis['has_images'] is True
        
        # Extract text and images
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(image_pdf))
        
        image_extractor = ImageExtractor(default_config['images'])
        all_images = []
        
        import fitz
        with fitz.open(str(image_pdf)) as doc:
            for page_num in range(len(doc)):
                page = doc[page_num]
                images = image_extractor.extract_from_page(
                    page,
                    str(temp_output_dir / 'images'),
                    page_num
                )
                all_images.extend(images)
        
        # Convert
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(
            pages_data,
            images=all_images
        )
        
        # Should contain image references if images were extracted
        if len(all_images) > 0:
            assert '![' in markdown
    
    def test_pdf_with_tables_conversion(self, table_pdf, temp_output_dir, default_config):
        """Test conversion of PDF with tables."""
        if not Path(table_pdf).exists():
            pytest.skip("Table PDF fixture not available")
        
        # Analyze
        with PDFAnalyzer(str(table_pdf)) as analyzer:
            analysis = analyzer.analyze()
            # May or may not detect tables depending on heuristics
        
        # Extract text
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(table_pdf))
        
        # Convert
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        assert len(markdown) > 0
    
    def test_mixed_content_conversion(self, mixed_content_pdf, temp_output_dir, default_config):
        """Test conversion of PDF with mixed content."""
        if not Path(mixed_content_pdf).exists():
            pytest.skip("Mixed content PDF fixture not available")
        
        # Full pipeline
        with PDFAnalyzer(str(mixed_content_pdf)) as analyzer:
            analysis = analyzer.analyze()
            plan = analyzer.get_processing_plan()
        
        # Extract based on plan
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(mixed_content_pdf))
        
        # Extract images if needed
        all_images = []
        if plan['extract_images']:
            image_extractor = ImageExtractor(default_config['images'])
            import fitz
            with fitz.open(str(mixed_content_pdf)) as doc:
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    images = image_extractor.extract_from_page(
                        page,
                        str(temp_output_dir / 'images'),
                        page_num
                    )
                    all_images.extend(images)
        
        # Convert
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(
            pages_data,
            images=all_images,
            metadata=analysis.get('metadata')
        )
        
        # Verify
        pdf_text = ''.join(p['text'] for p in pages_data)
        verifier = QualityVerifier(default_config['verification'])
        
        md_path = temp_output_dir / "mixed_output.md"
        report = verifier.verify_conversion(
            str(mixed_content_pdf),
            str(md_path),
            pdf_text,
            markdown,
            {
                'table_count': 0,
                'image_count': len(all_images)
            }
        )
        
        assert report is not None
        assert 'overall_score' in report
    
    def test_empty_pdf_handling(self, empty_pdf, temp_output_dir, default_config):
        """Test handling of empty PDF."""
        if not Path(empty_pdf).exists():
            pytest.skip("Empty PDF fixture not available")
        
        # Should handle gracefully
        with PDFAnalyzer(str(empty_pdf)) as analyzer:
            analysis = analyzer.analyze()
            assert analysis['page_count'] >= 1
            assert analysis['total_text_length'] == 0
        
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(empty_pdf))
        
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        # Should produce minimal output
        assert isinstance(markdown, str)


@pytest.mark.integration
class TestProcessingPlan:
    """Test processing plan generation and execution."""
    
    def test_text_based_pdf_plan(self, simple_text_pdf):
        """Test processing plan for text-based PDF."""
        if not Path(simple_text_pdf).exists():
            pytest.skip("Simple text PDF fixture not available")
        
        with PDFAnalyzer(str(simple_text_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            assert plan['use_text_extraction'] is True
            assert plan['use_ocr'] is False
            assert 'estimated_time' in plan
    
    def test_scanned_pdf_plan(self, scanned_pdf):
        """Test processing plan for scanned PDF."""
        if not Path(scanned_pdf).exists():
            pytest.skip("Scanned PDF fixture not available")
        
        with PDFAnalyzer(str(scanned_pdf)) as analyzer:
            analyzer.analyze()
            plan = analyzer.get_processing_plan()
            
            # Scanned PDF should need OCR
            assert plan['use_ocr'] is True


@pytest.mark.integration
class TestQualityVerification:
    """Test quality verification in integration context."""
    
    def test_high_quality_conversion(self, simple_text_pdf, temp_output_dir, default_config):
        """Test verification of high-quality conversion."""
        if not Path(simple_text_pdf).exists():
            pytest.skip("Simple text PDF fixture not available")
        
        # Perform conversion
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(simple_text_pdf))
        
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        # Verify
        pdf_text = ''.join(p['text'] for p in pages_data)
        verifier = QualityVerifier(default_config['verification'])
        
        md_path = temp_output_dir / "high_quality.md"
        report = verifier.verify_conversion(
            str(simple_text_pdf),
            str(md_path),
            pdf_text,
            markdown
        )
        
        # Should have reasonable score
        assert report['overall_score'] > 50
    
    def test_verification_report_structure(self, simple_text_pdf, temp_output_dir, default_config):
        """Test structure of verification report."""
        if not Path(simple_text_pdf).exists():
            pytest.skip("Simple text PDF fixture not available")
        
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(simple_text_pdf))
        
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        pdf_text = ''.join(p['text'] for p in pages_data)
        verifier = QualityVerifier(default_config['verification'])
        
        md_path = temp_output_dir / "test.md"
        report = verifier.verify_conversion(
            str(simple_text_pdf),
            str(md_path),
            pdf_text,
            markdown
        )
        
        # Verify report structure
        required_keys = [
            'pdf_file', 'markdown_file', 'timestamp',
            'overall_score', 'passed', 'metrics',
            'warnings', 'errors'
        ]
        
        for key in required_keys:
            assert key in report, f"Missing key: {key}"
        
        # Verify metrics structure
        assert 'content' in report['metrics']
        assert 'structure' in report['metrics']
        assert 'similarity' in report['metrics']


@pytest.mark.integration
@pytest.mark.slow
class TestLargeDocuments:
    """Test handling of larger documents."""
    
    def test_multipage_performance(self, multipage_pdf, temp_output_dir, default_config):
        """Test performance with multi-page document."""
        if not Path(multipage_pdf).exists():
            pytest.skip("Multipage PDF fixture not available")
        
        import time
        
        start_time = time.time()
        
        # Full conversion
        with PDFAnalyzer(str(multipage_pdf)) as analyzer:
            analysis = analyzer.analyze()
        
        text_extractor = TextExtractor(default_config['markdown'])
        pages_data = text_extractor.extract_from_pdf(str(multipage_pdf))
        
        converter = MarkdownConverter(default_config['markdown'])
        markdown = converter.convert_document_to_markdown(pages_data)
        
        elapsed_time = time.time() - start_time
        
        # Should complete in reasonable time (adjust threshold as needed)
        assert elapsed_time < 30  # 30 seconds for test PDFs
        assert len(markdown) > 0


@pytest.mark.integration
class TestErrorHandling:
    """Test error handling in integration scenarios."""
    
    def test_invalid_pdf_path(self, default_config):
        """Test handling of invalid PDF path."""
        with pytest.raises(Exception):
            with PDFAnalyzer("/nonexistent/file.pdf") as analyzer:
                analyzer.analyze()
    
    def test_corrupted_pdf_handling(self, temp_output_dir):
        """Test handling of corrupted PDF."""
        # Create a fake PDF file
        fake_pdf = temp_output_dir / "fake.pdf"
        fake_pdf.write_text("This is not a PDF")
        
        with pytest.raises(Exception):
            with PDFAnalyzer(str(fake_pdf)) as analyzer:
                analyzer.analyze()
    
    def test_extraction_with_invalid_page_range(self, simple_text_pdf, default_config):
        """Test extraction with invalid page range."""
        if not Path(simple_text_pdf).exists():
            pytest.skip("Simple text PDF fixture not available")
        
        text_extractor = TextExtractor(default_config['markdown'])
        
        # Should handle gracefully or raise appropriate error
        try:
            pages_data = text_extractor.extract_from_pdf(
                str(simple_text_pdf),
                page_range=(999, 1000)
            )
            # If it doesn't raise, should return empty list
            assert len(pages_data) == 0
        except Exception:
            # Expected behavior
            pass

# Made with Bob
