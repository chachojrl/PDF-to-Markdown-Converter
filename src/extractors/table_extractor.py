"""
Table extraction module for PDFs.
"""

import pdfplumber
from typing import Dict, List, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TableExtractor:
    """Extract tables from PDF pages."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize table extractor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.table_settings = {
            'vertical_strategy': 'lines',
            'horizontal_strategy': 'lines',
            'snap_tolerance': 3,
            'join_tolerance': 3,
            'edge_min_length': 3,
            'min_words_vertical': 3,
            'min_words_horizontal': 1
        }
    
    def extract_from_page(self, pdf_path: str, page_num: int) -> List[Dict]:
        """
        Extract tables from a specific PDF page.
        
        Args:
            pdf_path: Path to PDF file
            page_num: Page number (0-indexed)
            
        Returns:
            List of extracted tables
        """
        tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if page_num >= len(pdf.pages):
                    logger.warning(f"Page {page_num} out of range")
                    return tables
                
                page = pdf.pages[page_num]
                
                # Extract tables with settings
                page_tables = page.extract_tables(self.table_settings)
                
                for i, table_data in enumerate(page_tables):
                    if table_data:
                        table_info = self._process_table(table_data, page_num, i)
                        tables.append(table_info)
                
                logger.debug(f"Extracted {len(tables)} tables from page {page_num}")
        
        except Exception as e:
            logger.error(f"Error extracting tables from page {page_num}: {e}")
        
        return tables
    
    def _process_table(self, table_data: List[List], page_num: int, table_index: int) -> Dict:
        """
        Process raw table data into structured format.
        
        Args:
            table_data: Raw table data from pdfplumber
            page_num: Page number
            table_index: Table index on page
            
        Returns:
            Processed table information
        """
        # Clean table data (remove None values)
        cleaned_data = []
        for row in table_data:
            cleaned_row = [cell.strip() if cell else '' for cell in row]
            cleaned_data.append(cleaned_row)
        
        # Detect header row (usually first row)
        has_header = self._detect_header(cleaned_data)
        
        # Calculate table dimensions
        num_rows = len(cleaned_data)
        num_cols = len(cleaned_data[0]) if cleaned_data else 0
        
        return {
            'page_number': page_num,
            'table_index': table_index,
            'data': cleaned_data,
            'has_header': has_header,
            'num_rows': num_rows,
            'num_cols': num_cols
        }
    
    def _detect_header(self, table_data: List[List]) -> bool:
        """
        Detect if table has a header row.
        
        Args:
            table_data: Table data
            
        Returns:
            True if header detected
        """
        if not table_data or len(table_data) < 2:
            return False
        
        # Simple heuristic: first row is header if it's different from others
        first_row = table_data[0]
        
        # Check if first row cells are non-empty
        non_empty = sum(1 for cell in first_row if cell.strip())
        
        return non_empty >= len(first_row) * 0.5
    
    def extract_from_pdf(self, pdf_path: str, page_range: Optional[tuple] = None) -> List[Dict]:
        """
        Extract tables from entire PDF or page range.
        
        Args:
            pdf_path: Path to PDF file
            page_range: Optional tuple (start, end) for page range
            
        Returns:
            List of all extracted tables
        """
        all_tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                start = page_range[0] if page_range else 0
                end = page_range[1] if page_range else len(pdf.pages)
                
                for page_num in range(start, min(end, len(pdf.pages))):
                    page_tables = self.extract_from_page(pdf_path, page_num)
                    all_tables.extend(page_tables)
                
                logger.info(f"Extracted {len(all_tables)} tables from PDF")
        
        except Exception as e:
            logger.error(f"Error extracting tables from PDF: {e}")
            raise
        
        return all_tables
    
    def table_to_markdown(self, table: Dict) -> str:
        """
        Convert table to Markdown format.
        
        Args:
            table: Table dictionary
            
        Returns:
            Markdown table string
        """
        data = table['data']
        if not data:
            return ""
        
        markdown_lines = []
        
        # Determine column widths for alignment
        num_cols = table['num_cols']
        col_widths = [0] * num_cols
        
        for row in data:
            for i, cell in enumerate(row):
                if i < num_cols:
                    col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Build markdown table
        for i, row in enumerate(data):
            # Pad cells to column width
            padded_cells = []
            for j, cell in enumerate(row):
                if j < num_cols:
                    padded_cells.append(str(cell).ljust(col_widths[j]))
            
            markdown_lines.append('| ' + ' | '.join(padded_cells) + ' |')
            
            # Add separator after header row
            if i == 0 and table['has_header']:
                separator = '|'
                for width in col_widths:
                    separator += ' ' + '-' * width + ' |'
                markdown_lines.append(separator)
        
        return '\n'.join(markdown_lines)
    
    def detect_table_regions(self, pdf_path: str, page_num: int) -> List[Dict]:
        """
        Detect table regions on a page without extracting content.
        
        Args:
            pdf_path: Path to PDF file
            page_num: Page number
            
        Returns:
            List of table region bounding boxes
        """
        regions = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                if page_num >= len(pdf.pages):
                    return regions
                
                page = pdf.pages[page_num]
                
                # Find tables
                tables = page.find_tables()
                
                for i, table in enumerate(tables):
                    regions.append({
                        'table_index': i,
                        'bbox': table.bbox,
                        'page_number': page_num
                    })
                
                logger.debug(f"Detected {len(regions)} table regions on page {page_num}")
        
        except Exception as e:
            logger.warning(f"Error detecting table regions: {e}")
        
        return regions

# Made with Bob
