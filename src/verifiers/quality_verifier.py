"""
Quality verification module for PDF to Markdown conversion.
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
import Levenshtein
from src.utils.logger import get_logger
from src.utils.file_handler import FileHandler

logger = get_logger(__name__)


class QualityVerifier:
    """Verify quality of PDF to Markdown conversion."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize quality verifier.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.thresholds = self.config.get('thresholds', {})
        self.char_diff_threshold = self.thresholds.get('character_diff_percent', 5.0)
        self.word_diff_threshold = self.thresholds.get('word_diff_percent', 3.0)
        self.text_similarity_min = self.thresholds.get('text_similarity_min', 85.0)
        self.layout_similarity_min = self.thresholds.get('layout_similarity_min', 80.0)
    
    def verify_conversion(
        self,
        pdf_path: str,
        markdown_path: str,
        pdf_text: str,
        markdown_content: str,
        extraction_data: Optional[Dict] = None
    ) -> Dict:
        """
        Perform comprehensive quality verification.
        
        Args:
            pdf_path: Path to original PDF
            markdown_path: Path to generated Markdown
            pdf_text: Extracted text from PDF
            markdown_content: Generated Markdown content
            extraction_data: Optional extraction metadata
            
        Returns:
            Verification report dictionary
        """
        logger.info("Starting quality verification")
        
        # Initialize report
        report = {
            'pdf_file': pdf_path,
            'markdown_file': markdown_path,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'overall_score': 0.0,
            'passed': False,
            'metrics': {},
            'warnings': [],
            'errors': []
        }
        
        # Content verification
        content_metrics = self._verify_content(pdf_text, markdown_content)
        report['metrics']['content'] = content_metrics
        
        # Structure verification
        structure_metrics = self._verify_structure(markdown_content, extraction_data)
        report['metrics']['structure'] = structure_metrics
        
        # Similarity scoring
        similarity_metrics = self._calculate_similarity(pdf_text, markdown_content)
        report['metrics']['similarity'] = similarity_metrics
        
        # Calculate overall score
        overall_score = self._calculate_overall_score(
            content_metrics,
            structure_metrics,
            similarity_metrics
        )
        report['overall_score'] = overall_score
        
        # Determine if passed
        report['passed'] = self._determine_pass(report)
        
        # Add warnings and errors
        self._add_warnings_and_errors(report)
        
        logger.info(f"Verification complete. Score: {overall_score:.1f}%, Passed: {report['passed']}")
        
        return report
    
    def _verify_content(self, pdf_text: str, markdown_content: str) -> Dict:
        """
        Verify content preservation.
        
        Args:
            pdf_text: Original PDF text
            markdown_content: Markdown content
            
        Returns:
            Content metrics dictionary
        """
        # Remove Markdown formatting for comparison
        md_text = self._strip_markdown(markdown_content)
        
        # Character count comparison
        pdf_chars = len(pdf_text)
        md_chars = len(md_text)
        char_diff = abs(pdf_chars - md_chars) / pdf_chars * 100 if pdf_chars > 0 else 0
        
        # Word count comparison
        pdf_words = len(pdf_text.split())
        md_words = len(md_text.split())
        word_diff = abs(pdf_words - md_words) / pdf_words * 100 if pdf_words > 0 else 0
        
        # Special characters preservation
        special_chars_preserved = self._check_special_chars(pdf_text, md_text)
        
        return {
            'pdf_character_count': pdf_chars,
            'markdown_character_count': md_chars,
            'character_diff_percent': round(char_diff, 2),
            'pdf_word_count': pdf_words,
            'markdown_word_count': md_words,
            'word_diff_percent': round(word_diff, 2),
            'special_chars_preserved': special_chars_preserved,
            'char_diff_acceptable': char_diff <= self.char_diff_threshold,
            'word_diff_acceptable': word_diff <= self.word_diff_threshold
        }
    
    def _strip_markdown(self, markdown: str) -> str:
        """
        Strip Markdown formatting to get plain text.
        
        Args:
            markdown: Markdown content
            
        Returns:
            Plain text
        """
        # Remove Markdown syntax
        text = re.sub(r'#{1,6}\s+', '', markdown)  # Headers
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)  # Bold
        text = re.sub(r'\*(.+?)\*', r'\1', text)  # Italic
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)  # Images
        text = re.sub(r'\[(.+?)\]\(.*?\)', r'\1', text)  # Links
        text = re.sub(r'`(.+?)`', r'\1', text)  # Inline code
        text = re.sub(r'^[-*+]\s+', '', text, flags=re.MULTILINE)  # Lists
        text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)  # Numbered lists
        text = re.sub(r'^\|.*\|$', '', text, flags=re.MULTILINE)  # Tables
        text = re.sub(r'^>+\s+', '', text, flags=re.MULTILINE)  # Blockquotes
        text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)  # Comments
        
        return text.strip()
    
    def _check_special_chars(self, original: str, converted: str) -> bool:
        """
        Check if special characters are preserved.
        
        Args:
            original: Original text
            converted: Converted text
            
        Returns:
            True if special characters preserved
        """
        # Check for common special characters
        special_chars = set('©®™€£¥§¶†‡•…""''—–')
        
        original_specials = set(c for c in original if c in special_chars)
        converted_specials = set(c for c in converted if c in special_chars)
        
        # Allow some loss but not complete loss
        if not original_specials:
            return True
        
        preservation_rate = len(converted_specials) / len(original_specials)
        return preservation_rate >= 0.8
    
    def _verify_structure(self, markdown_content: str, extraction_data: Optional[Dict]) -> Dict:
        """
        Verify document structure.
        
        Args:
            markdown_content: Markdown content
            extraction_data: Extraction metadata
            
        Returns:
            Structure metrics dictionary
        """
        # Count headings
        heading_count = len(re.findall(r'^#{1,6}\s+', markdown_content, re.MULTILINE))
        
        # Count lists
        list_count = len(re.findall(r'^[-*+]\s+', markdown_content, re.MULTILINE))
        list_count += len(re.findall(r'^\d+\.\s+', markdown_content, re.MULTILINE))
        
        # Count tables
        table_count = len(re.findall(r'^\|.*\|$', markdown_content, re.MULTILINE)) // 2
        
        # Count images
        image_count = len(re.findall(r'!\[.*?\]\(.*?\)', markdown_content))
        
        metrics = {
            'heading_count': heading_count,
            'list_item_count': list_count,
            'table_count': table_count,
            'image_count': image_count
        }
        
        # Compare with extraction data if available
        if extraction_data:
            expected_tables = extraction_data.get('table_count', 0)
            expected_images = extraction_data.get('image_count', 0)
            
            metrics['table_count_match'] = table_count >= expected_tables * 0.8
            metrics['image_count_match'] = image_count >= expected_images * 0.8
        else:
            metrics['table_count_match'] = True
            metrics['image_count_match'] = True
        
        return metrics
    
    def _calculate_similarity(self, pdf_text: str, markdown_content: str) -> Dict:
        """
        Calculate text similarity metrics.
        
        Args:
            pdf_text: Original PDF text
            markdown_content: Markdown content
            
        Returns:
            Similarity metrics dictionary
        """
        # Strip markdown for comparison
        md_text = self._strip_markdown(markdown_content)
        
        # Normalize texts
        pdf_normalized = self._normalize_text(pdf_text)
        md_normalized = self._normalize_text(md_text)
        
        # Calculate Levenshtein similarity
        if pdf_normalized and md_normalized:
            similarity_ratio = Levenshtein.ratio(pdf_normalized, md_normalized) * 100
        else:
            similarity_ratio = 0.0
        
        # Calculate layout similarity (based on line structure)
        layout_similarity = self._calculate_layout_similarity(pdf_text, md_text)
        
        return {
            'text_similarity': round(similarity_ratio, 2),
            'layout_similarity': round(layout_similarity, 2),
            'text_similarity_acceptable': similarity_ratio >= self.text_similarity_min,
            'layout_similarity_acceptable': layout_similarity >= self.layout_similarity_min
        }
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize text for comparison.
        
        Args:
            text: Input text
            
        Returns:
            Normalized text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove punctuation for better comparison
        text = re.sub(r'[^\w\s]', '', text)
        
        return text.strip()
    
    def _calculate_layout_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate layout similarity based on line structure.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity percentage
        """
        lines1 = [line.strip() for line in text1.split('\n') if line.strip()]
        lines2 = [line.strip() for line in text2.split('\n') if line.strip()]
        
        if not lines1 or not lines2:
            return 0.0
        
        # Compare line counts
        line_count_similarity = min(len(lines1), len(lines2)) / max(len(lines1), len(lines2))
        
        # Compare paragraph structure (empty lines)
        para_count1 = text1.count('\n\n')
        para_count2 = text2.count('\n\n')
        para_similarity = min(para_count1, para_count2) / max(para_count1, para_count2, 1)
        
        # Average the similarities
        return (line_count_similarity + para_similarity) / 2 * 100
    
    def _calculate_overall_score(
        self,
        content_metrics: Dict,
        structure_metrics: Dict,
        similarity_metrics: Dict
    ) -> float:
        """
        Calculate overall quality score.
        
        Args:
            content_metrics: Content verification metrics
            structure_metrics: Structure verification metrics
            similarity_metrics: Similarity metrics
            
        Returns:
            Overall score (0-100)
        """
        scores = []
        
        # Content score (40% weight)
        content_score = 100
        if not content_metrics['char_diff_acceptable']:
            content_score -= 20
        if not content_metrics['word_diff_acceptable']:
            content_score -= 20
        if not content_metrics['special_chars_preserved']:
            content_score -= 10
        scores.append(content_score * 0.4)
        
        # Structure score (20% weight)
        structure_score = 100
        if not structure_metrics.get('table_count_match', True):
            structure_score -= 25
        if not structure_metrics.get('image_count_match', True):
            structure_score -= 25
        scores.append(structure_score * 0.2)
        
        # Similarity score (40% weight)
        similarity_score = (
            similarity_metrics['text_similarity'] * 0.6 +
            similarity_metrics['layout_similarity'] * 0.4
        )
        scores.append(similarity_score * 0.4)
        
        return round(sum(scores), 2)
    
    def _determine_pass(self, report: Dict) -> bool:
        """
        Determine if conversion passed quality checks.
        
        Args:
            report: Verification report
            
        Returns:
            True if passed
        """
        metrics = report['metrics']
        
        # Check content metrics
        content = metrics['content']
        if not content['char_diff_acceptable'] or not content['word_diff_acceptable']:
            return False
        
        # Check similarity metrics
        similarity = metrics['similarity']
        if not similarity['text_similarity_acceptable']:
            return False
        
        # Check overall score
        if report['overall_score'] < 80:
            return False
        
        return True
    
    def _add_warnings_and_errors(self, report: Dict) -> None:
        """
        Add warnings and errors to report.
        
        Args:
            report: Verification report (modified in place)
        """
        metrics = report['metrics']
        
        # Content warnings
        content = metrics['content']
        if content['character_diff_percent'] > self.char_diff_threshold:
            report['warnings'].append(
                f"Character count difference ({content['character_diff_percent']:.1f}%) "
                f"exceeds threshold ({self.char_diff_threshold}%)"
            )
        
        if content['word_diff_percent'] > self.word_diff_threshold:
            report['warnings'].append(
                f"Word count difference ({content['word_diff_percent']:.1f}%) "
                f"exceeds threshold ({self.word_diff_threshold}%)"
            )
        
        if not content['special_chars_preserved']:
            report['warnings'].append("Special characters may not be fully preserved")
        
        # Similarity warnings
        similarity = metrics['similarity']
        if similarity['text_similarity'] < self.text_similarity_min:
            report['errors'].append(
                f"Text similarity ({similarity['text_similarity']:.1f}%) "
                f"below minimum ({self.text_similarity_min}%)"
            )
        
        if similarity['layout_similarity'] < self.layout_similarity_min:
            report['warnings'].append(
                f"Layout similarity ({similarity['layout_similarity']:.1f}%) "
                f"below minimum ({self.layout_similarity_min}%)"
            )
        
        # Structure warnings
        structure = metrics['structure']
        if not structure.get('table_count_match', True):
            report['warnings'].append("Table count mismatch detected")
        
        if not structure.get('image_count_match', True):
            report['warnings'].append("Image count mismatch detected")
    
    def save_report(self, report: Dict, output_path: str) -> None:
        """
        Save verification report to JSON file.
        
        Args:
            report: Verification report
            output_path: Path to save report
        """
        try:
            FileHandler.write_file(
                output_path,
                json.dumps(report, indent=2)
            )
            logger.info(f"Verification report saved: {output_path}")
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            raise

# Made with Bob
