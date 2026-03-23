"""
Unit tests for quality verification module.
"""

import pytest
import json
from pathlib import Path
from src.verifiers.quality_verifier import QualityVerifier


class TestQualityVerifier:
    """Test cases for QualityVerifier class."""
    
    def test_initialization(self):
        """Test QualityVerifier initialization."""
        config = {
            'thresholds': {
                'character_diff_percent': 5.0,
                'word_diff_percent': 3.0,
                'text_similarity_min': 85.0,
                'layout_similarity_min': 80.0
            }
        }
        verifier = QualityVerifier(config)
        
        assert verifier.config == config
        assert verifier.char_diff_threshold == 5.0
        assert verifier.word_diff_threshold == 3.0
        assert verifier.text_similarity_min == 85.0
        assert verifier.layout_similarity_min == 80.0
    
    def test_initialization_with_defaults(self):
        """Test QualityVerifier initialization with defaults."""
        verifier = QualityVerifier()
        
        assert verifier.config == {}
        assert verifier.char_diff_threshold == 5.0
        assert verifier.word_diff_threshold == 3.0
    
    def test_strip_markdown(self, quality_verifier, sample_markdown):
        """Test stripping Markdown formatting."""
        result = quality_verifier._strip_markdown(sample_markdown)
        
        assert isinstance(result, str)
        # Should not contain Markdown syntax
        assert '##' not in result
        assert '|' not in result or result.count('|') < 5
        assert '![' not in result
    
    def test_strip_markdown_headers(self, quality_verifier):
        """Test stripping Markdown headers."""
        markdown = "# Header 1\n## Header 2\n### Header 3"
        result = quality_verifier._strip_markdown(markdown)
        
        assert '#' not in result
        assert 'Header 1' in result
        assert 'Header 2' in result
    
    def test_strip_markdown_bold_italic(self, quality_verifier):
        """Test stripping bold and italic."""
        markdown = "**bold text** and *italic text*"
        result = quality_verifier._strip_markdown(markdown)
        
        assert '**' not in result
        assert 'bold text' in result
        assert 'italic text' in result
    
    def test_strip_markdown_lists(self, quality_verifier):
        """Test stripping list markers."""
        markdown = "- Item 1\n- Item 2\n1. Numbered"
        result = quality_verifier._strip_markdown(markdown)
        
        assert 'Item 1' in result
        assert 'Item 2' in result
        assert 'Numbered' in result
    
    def test_strip_markdown_images(self, quality_verifier):
        """Test stripping image references."""
        markdown = "Text with ![alt text](image.png) image"
        result = quality_verifier._strip_markdown(markdown)
        
        assert '![' not in result
        assert 'image.png' not in result
    
    def test_strip_markdown_links(self, quality_verifier):
        """Test stripping links."""
        markdown = "Check [this link](http://example.com) out"
        result = quality_verifier._strip_markdown(markdown)
        
        assert 'this link' in result
        assert 'http://example.com' not in result
    
    def test_normalize_text(self, quality_verifier):
        """Test text normalization."""
        text = "  Multiple   Spaces  And CAPS!  "
        result = quality_verifier._normalize_text(text)
        
        assert result == result.lower()
        assert '  ' not in result  # No double spaces
        assert not result.startswith(' ')
        assert not result.endswith(' ')
    
    def test_check_special_chars_preserved(self, quality_verifier):
        """Test special character preservation check."""
        original = "Text with © and ™ symbols"
        converted = "Text with © and ™ symbols"
        
        result = quality_verifier._check_special_chars(original, converted)
        assert result is True
    
    def test_check_special_chars_lost(self, quality_verifier):
        """Test detection of lost special characters."""
        original = "Text with © and ™ symbols"
        converted = "Text with and symbols"
        
        result = quality_verifier._check_special_chars(original, converted)
        assert result is False
    
    def test_check_special_chars_no_specials(self, quality_verifier):
        """Test with no special characters."""
        original = "Plain text"
        converted = "Plain text"
        
        result = quality_verifier._check_special_chars(original, converted)
        assert result is True
    
    def test_verify_content(self, quality_verifier):
        """Test content verification."""
        pdf_text = "This is the original PDF text with 100 characters approximately for testing purposes."
        md_content = "# Title\n\nThis is the original PDF text with 100 characters approximately for testing purposes."
        
        metrics = quality_verifier._verify_content(pdf_text, md_content)
        
        assert 'pdf_character_count' in metrics
        assert 'markdown_character_count' in metrics
        assert 'character_diff_percent' in metrics
        assert 'word_diff_percent' in metrics
        assert 'char_diff_acceptable' in metrics
        assert 'word_diff_acceptable' in metrics
    
    def test_verify_content_identical(self, quality_verifier):
        """Test content verification with identical text."""
        text = "Identical text content"
        
        metrics = quality_verifier._verify_content(text, text)
        
        assert metrics['character_diff_percent'] == 0.0
        assert metrics['word_diff_percent'] == 0.0
        assert metrics['char_diff_acceptable'] is True
        assert metrics['word_diff_acceptable'] is True
    
    def test_verify_content_large_diff(self, quality_verifier):
        """Test content verification with large difference."""
        pdf_text = "Original text with many words"
        md_content = "Different"
        
        metrics = quality_verifier._verify_content(pdf_text, md_content)
        
        assert metrics['character_diff_percent'] > 50
        assert metrics['char_diff_acceptable'] is False
    
    def test_verify_structure(self, quality_verifier, sample_markdown):
        """Test structure verification."""
        extraction_data = {
            'table_count': 1,
            'image_count': 0
        }
        
        metrics = quality_verifier._verify_structure(sample_markdown, extraction_data)
        
        assert 'heading_count' in metrics
        assert 'list_item_count' in metrics
        assert 'table_count' in metrics
        assert 'image_count' in metrics
        assert metrics['heading_count'] > 0
    
    def test_verify_structure_no_extraction_data(self, quality_verifier, sample_markdown):
        """Test structure verification without extraction data."""
        metrics = quality_verifier._verify_structure(sample_markdown, None)
        
        assert 'table_count_match' in metrics
        assert 'image_count_match' in metrics
        assert metrics['table_count_match'] is True
        assert metrics['image_count_match'] is True
    
    def test_calculate_similarity(self, quality_verifier):
        """Test similarity calculation."""
        pdf_text = "This is a test document with some content"
        md_content = "# Title\n\nThis is a test document with some content"
        
        metrics = quality_verifier._calculate_similarity(pdf_text, md_content)
        
        assert 'text_similarity' in metrics
        assert 'layout_similarity' in metrics
        assert 'text_similarity_acceptable' in metrics
        assert 'layout_similarity_acceptable' in metrics
        assert 0 <= metrics['text_similarity'] <= 100
        assert 0 <= metrics['layout_similarity'] <= 100
    
    def test_calculate_similarity_identical(self, quality_verifier):
        """Test similarity with identical text."""
        text = "Identical text content"
        
        metrics = quality_verifier._calculate_similarity(text, text)
        
        assert metrics['text_similarity'] == 100.0
    
    def test_calculate_layout_similarity(self, quality_verifier):
        """Test layout similarity calculation."""
        text1 = "Line 1\nLine 2\nLine 3"
        text2 = "Line 1\nLine 2\nLine 3"
        
        similarity = quality_verifier._calculate_layout_similarity(text1, text2)
        
        assert similarity == 100.0
    
    def test_calculate_layout_similarity_different(self, quality_verifier):
        """Test layout similarity with different structure."""
        text1 = "Line 1\nLine 2\nLine 3"
        text2 = "Single line"
        
        similarity = quality_verifier._calculate_layout_similarity(text1, text2)
        
        assert similarity < 100.0
    
    def test_calculate_overall_score(self, quality_verifier):
        """Test overall score calculation."""
        content_metrics = {
            'char_diff_acceptable': True,
            'word_diff_acceptable': True,
            'special_chars_preserved': True
        }
        structure_metrics = {
            'table_count_match': True,
            'image_count_match': True
        }
        similarity_metrics = {
            'text_similarity': 95.0,
            'layout_similarity': 90.0
        }
        
        score = quality_verifier._calculate_overall_score(
            content_metrics,
            structure_metrics,
            similarity_metrics
        )
        
        assert 0 <= score <= 100
        assert score > 80  # Should be high with good metrics
    
    def test_calculate_overall_score_poor_metrics(self, quality_verifier):
        """Test overall score with poor metrics."""
        content_metrics = {
            'char_diff_acceptable': False,
            'word_diff_acceptable': False,
            'special_chars_preserved': False
        }
        structure_metrics = {
            'table_count_match': False,
            'image_count_match': False
        }
        similarity_metrics = {
            'text_similarity': 50.0,
            'layout_similarity': 50.0
        }
        
        score = quality_verifier._calculate_overall_score(
            content_metrics,
            structure_metrics,
            similarity_metrics
        )
        
        assert score < 80  # Should be low with poor metrics
    
    def test_determine_pass_good_conversion(self, quality_verifier):
        """Test pass determination with good conversion."""
        report = {
            'overall_score': 90.0,
            'metrics': {
                'content': {
                    'char_diff_acceptable': True,
                    'word_diff_acceptable': True
                },
                'similarity': {
                    'text_similarity_acceptable': True
                }
            }
        }
        
        passed = quality_verifier._determine_pass(report)
        assert passed is True
    
    def test_determine_pass_poor_conversion(self, quality_verifier):
        """Test pass determination with poor conversion."""
        report = {
            'overall_score': 60.0,
            'metrics': {
                'content': {
                    'char_diff_acceptable': False,
                    'word_diff_acceptable': False
                },
                'similarity': {
                    'text_similarity_acceptable': False
                }
            }
        }
        
        passed = quality_verifier._determine_pass(report)
        assert passed is False
    
    def test_add_warnings_and_errors(self, quality_verifier):
        """Test adding warnings and errors to report."""
        report = {
            'warnings': [],
            'errors': [],
            'metrics': {
                'content': {
                    'character_diff_percent': 10.0,
                    'word_diff_percent': 5.0,
                    'special_chars_preserved': False
                },
                'similarity': {
                    'text_similarity': 70.0,
                    'layout_similarity': 75.0
                },
                'structure': {
                    'table_count_match': False,
                    'image_count_match': True
                }
            }
        }
        
        quality_verifier._add_warnings_and_errors(report)
        
        assert len(report['warnings']) > 0
        assert len(report['errors']) > 0
    
    def test_verify_conversion_complete(self, quality_verifier, simple_text_pdf, temp_output_dir):
        """Test complete verification process."""
        pdf_text = "This is sample PDF text content for testing."
        md_content = "# Document\n\nThis is sample PDF text content for testing."
        md_path = temp_output_dir / "output.md"
        
        report = quality_verifier.verify_conversion(
            str(simple_text_pdf),
            str(md_path),
            pdf_text,
            md_content
        )
        
        assert 'pdf_file' in report
        assert 'markdown_file' in report
        assert 'timestamp' in report
        assert 'overall_score' in report
        assert 'passed' in report
        assert 'metrics' in report
        assert 'warnings' in report
        assert 'errors' in report
        
        assert isinstance(report['overall_score'], float)
        assert isinstance(report['passed'], bool)
    
    def test_verify_conversion_with_extraction_data(self, quality_verifier, simple_text_pdf, temp_output_dir):
        """Test verification with extraction data."""
        pdf_text = "Sample text"
        md_content = "# Title\n\nSample text"
        md_path = temp_output_dir / "output.md"
        
        extraction_data = {
            'table_count': 0,
            'image_count': 0
        }
        
        report = quality_verifier.verify_conversion(
            str(simple_text_pdf),
            str(md_path),
            pdf_text,
            md_content,
            extraction_data
        )
        
        assert report is not None
        assert 'metrics' in report
        assert 'structure' in report['metrics']
    
    def test_save_report(self, quality_verifier, temp_output_dir):
        """Test saving verification report."""
        report = {
            'pdf_file': 'test.pdf',
            'markdown_file': 'test.md',
            'overall_score': 85.5,
            'passed': True,
            'metrics': {},
            'warnings': [],
            'errors': []
        }
        
        report_path = temp_output_dir / "report.json"
        quality_verifier.save_report(report, str(report_path))
        
        assert report_path.exists()
        
        # Verify content
        with open(report_path, 'r') as f:
            loaded_report = json.load(f)
        
        assert loaded_report['overall_score'] == 85.5
        assert loaded_report['passed'] is True


class TestQualityVerifierEdgeCases:
    """Test edge cases for quality verification."""
    
    def test_verify_empty_content(self, quality_verifier):
        """Test verification with empty content."""
        metrics = quality_verifier._verify_content("", "")
        
        assert metrics['pdf_character_count'] == 0
        assert metrics['markdown_character_count'] == 0
    
    def test_verify_very_long_content(self, quality_verifier):
        """Test verification with very long content."""
        long_text = "A" * 10000
        
        metrics = quality_verifier._verify_content(long_text, long_text)
        
        assert metrics['character_diff_percent'] == 0.0
    
    def test_similarity_with_empty_text(self, quality_verifier):
        """Test similarity calculation with empty text."""
        metrics = quality_verifier._calculate_similarity("", "")
        
        assert metrics['text_similarity'] == 0.0
    
    def test_layout_similarity_empty_lines(self, quality_verifier):
        """Test layout similarity with empty lines."""
        similarity = quality_verifier._calculate_layout_similarity("", "")
        
        assert similarity == 0.0

# Made with Bob
