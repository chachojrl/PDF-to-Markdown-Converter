"""
PDF analyzer module for detecting content type and structure.
"""

import fitz  # PyMuPDF
from typing import Dict, List, Tuple
from enum import Enum
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ContentType(Enum):
    """PDF content type enumeration."""
    TEXT_BASED = "text_based"
    SCANNED = "scanned"
    MIXED = "mixed"
    EMPTY = "empty"


class PDFAnalyzer:
    """Analyze PDF content type and structure."""
    
    def __init__(self, pdf_path: str):
        """
        Initialize PDF analyzer.
        
        Args:
            pdf_path: Path to PDF file
        """
        self.pdf_path = pdf_path
        self.doc = None
        self.analysis_result = None
    
    def __enter__(self):
        """Context manager entry."""
        self.doc = fitz.open(self.pdf_path)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.doc:
            self.doc.close()
    
    def analyze(self) -> Dict:
        """
        Analyze PDF and return comprehensive analysis.
        
        Returns:
            Dictionary with analysis results
        """
        if not self.doc:
            raise RuntimeError("PDF not opened. Use context manager or call open().")
        
        logger.info(f"Analyzing PDF: {self.pdf_path}")
        
        page_count = len(self.doc)
        content_types = []
        has_images = False
        has_tables = False
        total_text_length = 0
        
        # Analyze each page
        for page_num in range(page_count):
            page = self.doc[page_num]
            
            # Check for text
            text = page.get_text().strip()
            text_length = len(text)
            total_text_length += text_length
            
            # Check for images
            image_list = page.get_images()
            if image_list:
                has_images = True
            
            # Determine page content type
            if text_length > 100:  # Significant text content
                page_type = ContentType.TEXT_BASED
            elif image_list:
                # Has images but little/no text - likely scanned
                page_type = ContentType.SCANNED
            else:
                page_type = ContentType.EMPTY
            
            content_types.append(page_type)
        
        # Determine overall content type
        text_pages = sum(1 for ct in content_types if ct == ContentType.TEXT_BASED)
        scanned_pages = sum(1 for ct in content_types if ct == ContentType.SCANNED)
        
        if text_pages > scanned_pages * 2:
            overall_type = ContentType.TEXT_BASED
        elif scanned_pages > text_pages * 2:
            overall_type = ContentType.SCANNED
        elif text_pages > 0 and scanned_pages > 0:
            overall_type = ContentType.MIXED
        else:
            overall_type = ContentType.EMPTY
        
        # Detect tables (basic heuristic)
        has_tables = self._detect_tables()
        
        self.analysis_result = {
            'pdf_path': self.pdf_path,
            'page_count': page_count,
            'content_type': overall_type.value,
            'text_pages': text_pages,
            'scanned_pages': scanned_pages,
            'has_images': has_images,
            'has_tables': has_tables,
            'total_text_length': total_text_length,
            'page_types': [ct.value for ct in content_types],
            'metadata': self._extract_metadata()
        }
        
        logger.info(f"Analysis complete: {overall_type.value}, {page_count} pages")
        return self.analysis_result
    
    def _detect_tables(self) -> bool:
        """
        Detect if PDF contains tables (basic detection).
        
        Returns:
            True if tables detected
        """
        try:
            # Look for table-like structures in first few pages
            for page_num in range(min(5, len(self.doc))):
                page = self.doc[page_num]
                text = page.get_text()
                
                # Simple heuristic: look for multiple tab characters or aligned columns
                lines = text.split('\n')
                tab_lines = sum(1 for line in lines if '\t' in line or '  ' * 3 in line)
                
                if tab_lines > 3:  # Multiple lines with tabs/spacing
                    return True
            
            return False
        except Exception as e:
            logger.warning(f"Error detecting tables: {e}")
            return False
    
    def _extract_metadata(self) -> Dict:
        """
        Extract PDF metadata.
        
        Returns:
            Dictionary with metadata
        """
        try:
            metadata = self.doc.metadata
            return {
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'creation_date': metadata.get('creationDate', ''),
                'modification_date': metadata.get('modDate', '')
            }
        except Exception as e:
            logger.warning(f"Error extracting metadata: {e}")
            return {}
    
    def get_page_info(self, page_num: int) -> Dict:
        """
        Get detailed information about a specific page.
        
        Args:
            page_num: Page number (0-indexed)
            
        Returns:
            Dictionary with page information
        """
        if not self.doc:
            raise RuntimeError("PDF not opened.")
        
        if page_num < 0 or page_num >= len(self.doc):
            raise ValueError(f"Invalid page number: {page_num}")
        
        page = self.doc[page_num]
        text = page.get_text()
        images = page.get_images()
        
        return {
            'page_number': page_num,
            'text_length': len(text),
            'image_count': len(images),
            'width': page.rect.width,
            'height': page.rect.height,
            'rotation': page.rotation
        }
    
    def needs_ocr(self) -> bool:
        """
        Determine if PDF needs OCR processing.
        
        Returns:
            True if OCR is needed
        """
        if not self.analysis_result:
            self.analyze()
        
        content_type = self.analysis_result['content_type']
        return content_type in [ContentType.SCANNED.value, ContentType.MIXED.value]
    
    def get_processing_plan(self) -> Dict:
        """
        Generate processing plan based on analysis.
        
        Returns:
            Dictionary with processing recommendations
        """
        if not self.analysis_result:
            self.analyze()
        
        content_type = self.analysis_result['content_type']
        
        plan = {
            'use_text_extraction': content_type in [ContentType.TEXT_BASED.value, ContentType.MIXED.value],
            'use_ocr': content_type in [ContentType.SCANNED.value, ContentType.MIXED.value],
            'extract_images': self.analysis_result['has_images'],
            'extract_tables': self.analysis_result['has_tables'],
            'estimated_time': self._estimate_processing_time()
        }
        
        return plan
    
    def _estimate_processing_time(self) -> str:
        """
        Estimate processing time based on analysis.
        
        Returns:
            Estimated time as string
        """
        if not self.analysis_result:
            return "Unknown"
        
        page_count = self.analysis_result['page_count']
        content_type = self.analysis_result['content_type']
        
        if content_type == ContentType.TEXT_BASED.value:
            seconds = page_count * 1.5
        elif content_type == ContentType.SCANNED.value:
            seconds = page_count * 7
        else:  # MIXED
            seconds = page_count * 4
        
        if seconds < 60:
            return f"{int(seconds)} seconds"
        else:
            minutes = int(seconds / 60)
            return f"{minutes} minute{'s' if minutes > 1 else ''}"

# Made with Bob
