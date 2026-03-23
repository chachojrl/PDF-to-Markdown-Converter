"""
Text extraction module for text-based PDFs.
"""

import fitz  # PyMuPDF
from typing import Dict, List, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TextExtractor:
    """Extract text from text-based PDF pages."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize text extractor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.preserve_formatting = self.config.get('preserve_formatting', True)
    
    def extract_from_page(self, page: fitz.Page) -> Dict:
        """
        Extract text from a single PDF page.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Extract text with layout preservation
            text = page.get_text("text") if not self.preserve_formatting else page.get_text("blocks")
            
            # Get page dimensions
            rect = page.rect
            
            # Detect text blocks and their properties
            blocks = self._analyze_text_blocks(page)
            
            result = {
                'page_number': page.number,
                'text': text if isinstance(text, str) else self._blocks_to_text(text),
                'blocks': blocks,
                'width': rect.width,
                'height': rect.height,
                'has_text': len(text) > 0
            }
            
            logger.debug(f"Extracted text from page {page.number}: {len(result['text'])} characters")
            return result
            
        except Exception as e:
            logger.error(f"Error extracting text from page {page.number}: {e}")
            return {
                'page_number': page.number,
                'text': '',
                'blocks': [],
                'error': str(e)
            }
    
    def _blocks_to_text(self, blocks: List) -> str:
        """
        Convert text blocks to plain text.
        
        Args:
            blocks: List of text blocks from PyMuPDF
            
        Returns:
            Plain text string
        """
        text_parts = []
        for block in blocks:
            if len(block) >= 5 and block[6] == 0:  # Text block
                text_parts.append(block[4])
        
        return '\n'.join(text_parts)
    
    def _analyze_text_blocks(self, page: fitz.Page) -> List[Dict]:
        """
        Analyze text blocks to detect structure (headings, paragraphs, etc.).
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            List of analyzed text blocks
        """
        blocks = []
        
        try:
            # Get text with detailed formatting
            text_dict = page.get_text("dict")
            
            for block in text_dict.get("blocks", []):
                if block.get("type") == 0:  # Text block
                    block_info = {
                        'type': 'text',
                        'bbox': block.get('bbox'),
                        'lines': []
                    }
                    
                    for line in block.get("lines", []):
                        line_info = {
                            'text': '',
                            'spans': []
                        }
                        
                        for span in line.get("spans", []):
                            span_info = {
                                'text': span.get('text', ''),
                                'font': span.get('font', ''),
                                'size': span.get('size', 0),
                                'flags': span.get('flags', 0),  # Bold, italic, etc.
                                'color': span.get('color', 0)
                            }
                            line_info['spans'].append(span_info)
                            line_info['text'] += span_info['text']
                        
                        block_info['lines'].append(line_info)
                    
                    blocks.append(block_info)
        
        except Exception as e:
            logger.warning(f"Error analyzing text blocks: {e}")
        
        return blocks
    
    def detect_headings(self, blocks: List[Dict]) -> List[Dict]:
        """
        Detect headings based on font size and weight.
        
        Args:
            blocks: List of text blocks
            
        Returns:
            List of detected headings with levels
        """
        headings = []
        font_sizes = []
        
        # Collect all font sizes
        for block in blocks:
            for line in block.get('lines', []):
                for span in line.get('spans', []):
                    size = span.get('size', 0)
                    if size > 0:
                        font_sizes.append(size)
        
        if not font_sizes:
            return headings
        
        # Calculate average and determine heading thresholds
        avg_size = sum(font_sizes) / len(font_sizes)
        font_sizes_sorted = sorted(set(font_sizes), reverse=True)
        
        # Detect headings
        for block in blocks:
            for line in block.get('lines', []):
                line_text = line.get('text', '').strip()
                if not line_text:
                    continue
                
                # Get dominant font size in line
                sizes = [span.get('size', 0) for span in line.get('spans', [])]
                if not sizes:
                    continue
                
                max_size = max(sizes)
                
                # Determine if it's a heading and its level
                if max_size > avg_size * 1.2:  # Significantly larger than average
                    level = 1
                    for i, size in enumerate(font_sizes_sorted[:6]):  # Max 6 levels
                        if max_size <= size:
                            level = i + 1
                    
                    headings.append({
                        'text': line_text,
                        'level': min(level, 6),
                        'size': max_size
                    })
        
        return headings
    
    def detect_lists(self, text: str) -> List[Dict]:
        """
        Detect lists in text.
        
        Args:
            text: Text content
            
        Returns:
            List of detected list items
        """
        lists = []
        lines = text.split('\n')
        
        list_markers = ['•', '◦', '▪', '▫', '–', '-', '*', '→']
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Check for bullet points
            if any(line.startswith(marker) for marker in list_markers):
                lists.append({
                    'type': 'unordered',
                    'text': line.lstrip(''.join(list_markers)).strip(),
                    'line_number': i
                })
            
            # Check for numbered lists
            elif len(line) > 2 and line[0].isdigit() and line[1] in '.):':
                lists.append({
                    'type': 'ordered',
                    'text': line[2:].strip(),
                    'line_number': i
                })
        
        return lists
    
    def extract_from_pdf(self, pdf_path: str, page_range: Optional[tuple] = None) -> List[Dict]:
        """
        Extract text from entire PDF or page range.
        
        Args:
            pdf_path: Path to PDF file
            page_range: Optional tuple (start, end) for page range
            
        Returns:
            List of page extraction results
        """
        results = []
        
        try:
            with fitz.open(pdf_path) as doc:
                start = page_range[0] if page_range else 0
                end = page_range[1] if page_range else len(doc)
                
                for page_num in range(start, min(end, len(doc))):
                    page = doc[page_num]
                    result = self.extract_from_page(page)
                    results.append(result)
                
                logger.info(f"Extracted text from {len(results)} pages")
        
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise
        
        return results

# Made with Bob
