"""
Markdown conversion module for converting extracted content to Markdown format.
"""

import re
from typing import Dict, List, Optional
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MarkdownConverter:
    """Convert extracted PDF content to Markdown format."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Markdown converter.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.heading_detection = self.config.get('heading_detection', 'font_size')
        self.preserve_formatting = self.config.get('preserve_formatting', True)
        self.table_format = self.config.get('table_format', 'github')
    
    def convert_text_to_markdown(self, text: str, blocks: Optional[List[Dict]] = None) -> str:
        """
        Convert plain text to Markdown with structure detection.
        
        Args:
            text: Plain text content
            blocks: Optional text blocks with formatting info
            
        Returns:
            Markdown formatted text
        """
        if not text:
            return ""
        
        markdown_lines = []
        
        # If we have blocks with formatting info, use them
        if blocks:
            markdown_lines = self._convert_blocks_to_markdown(blocks)
        else:
            # Simple text conversion
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                if line:
                    # Detect and convert lists
                    if self._is_list_item(line):
                        markdown_lines.append(self._format_list_item(line))
                    else:
                        markdown_lines.append(line)
                else:
                    markdown_lines.append('')
        
        return '\n'.join(markdown_lines)
    
    def _convert_blocks_to_markdown(self, blocks: List[Dict]) -> List[str]:
        """
        Convert text blocks with formatting to Markdown.
        
        Args:
            blocks: List of text blocks with formatting
            
        Returns:
            List of Markdown lines
        """
        markdown_lines = []
        
        for block in blocks:
            if block.get('type') != 'text':
                continue
            
            for line in block.get('lines', []):
                line_text = line.get('text', '').strip()
                if not line_text:
                    markdown_lines.append('')
                    continue
                
                # Analyze spans for formatting
                spans = line.get('spans', [])
                if not spans:
                    markdown_lines.append(line_text)
                    continue
                
                # Check if this is a heading
                avg_size = sum(s.get('size', 0) for s in spans) / len(spans)
                is_bold = any(s.get('flags', 0) & 2**4 for s in spans)  # Bold flag
                
                if self._is_heading(avg_size, is_bold, line_text):
                    level = self._determine_heading_level(avg_size)
                    markdown_lines.append(f"{'#' * level} {line_text}")
                elif self._is_list_item(line_text):
                    markdown_lines.append(self._format_list_item(line_text))
                else:
                    # Apply inline formatting
                    formatted_text = self._apply_inline_formatting(line_text, spans)
                    markdown_lines.append(formatted_text)
        
        return markdown_lines
    
    def _is_heading(self, font_size: float, is_bold: bool, text: str) -> bool:
        """
        Determine if text is a heading.
        
        Args:
            font_size: Font size
            is_bold: Whether text is bold
            text: Text content
            
        Returns:
            True if heading
        """
        # Headings are typically larger and/or bold
        if font_size > 14:  # Larger than typical body text
            return True
        
        if is_bold and len(text) < 100:  # Bold and short
            return True
        
        return False
    
    def _determine_heading_level(self, font_size: float) -> int:
        """
        Determine heading level based on font size.
        
        Args:
            font_size: Font size
            
        Returns:
            Heading level (1-6)
        """
        if font_size >= 24:
            return 1
        elif font_size >= 20:
            return 2
        elif font_size >= 18:
            return 3
        elif font_size >= 16:
            return 4
        elif font_size >= 14:
            return 5
        else:
            return 6
    
    def _is_list_item(self, text: str) -> bool:
        """
        Check if text is a list item.
        
        Args:
            text: Text to check
            
        Returns:
            True if list item
        """
        list_markers = ['•', '◦', '▪', '▫', '–', '-', '*', '→', '○', '●']
        
        # Check for bullet points
        if any(text.startswith(marker) for marker in list_markers):
            return True
        
        # Check for numbered lists
        if re.match(r'^\d+[\.\):]', text):
            return True
        
        return False
    
    def _format_list_item(self, text: str) -> str:
        """
        Format text as Markdown list item.
        
        Args:
            text: List item text
            
        Returns:
            Formatted Markdown list item
        """
        # Remove existing markers
        text = re.sub(r'^[•◦▪▫–\-*→○●]\s*', '', text)
        text = re.sub(r'^\d+[\.\):]\s*', '', text)
        
        # Check if it was numbered
        if re.match(r'^\d+', text):
            return f"1. {text}"
        else:
            return f"- {text}"
    
    def _apply_inline_formatting(self, text: str, spans: List[Dict]) -> str:
        """
        Apply inline formatting (bold, italic) to text.
        
        Args:
            text: Text content
            spans: List of text spans with formatting
            
        Returns:
            Formatted text
        """
        # This is a simplified version
        # In a full implementation, you'd track which parts are bold/italic
        
        # Check if entire text is bold or italic
        all_bold = all(s.get('flags', 0) & 2**4 for s in spans if s.get('text'))
        all_italic = all(s.get('flags', 0) & 2**1 for s in spans if s.get('text'))
        
        if all_bold and all_italic:
            return f"***{text}***"
        elif all_bold:
            return f"**{text}**"
        elif all_italic:
            return f"*{text}*"
        
        return text
    
    def convert_table_to_markdown(self, table: Dict) -> str:
        """
        Convert table to Markdown format.
        
        Args:
            table: Table dictionary with data
            
        Returns:
            Markdown table string
        """
        data = table.get('data', [])
        if not data:
            return ""
        
        markdown_lines = []
        num_cols = table.get('num_cols', len(data[0]) if data else 0)
        
        # Calculate column widths
        col_widths = [0] * num_cols
        for row in data:
            for i, cell in enumerate(row[:num_cols]):
                col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Build table
        for i, row in enumerate(data):
            # Pad cells
            padded_cells = []
            for j in range(num_cols):
                cell = row[j] if j < len(row) else ''
                padded_cells.append(str(cell).ljust(col_widths[j]))
            
            markdown_lines.append('| ' + ' | '.join(padded_cells) + ' |')
            
            # Add separator after header
            if i == 0 and table.get('has_header', True):
                separator = '|'
                for width in col_widths:
                    separator += ' ' + '-' * width + ' |'
                markdown_lines.append(separator)
        
        return '\n'.join(markdown_lines)
    
    def convert_image_to_markdown(self, image: Dict, base_path: str = '', use_relative: bool = True) -> str:
        """
        Convert image reference to Markdown.
        
        Args:
            image: Image dictionary with path info
            base_path: Base path for relative image paths
            use_relative: Use relative paths with images/ prefix
            
        Returns:
            Markdown image reference
        """
        filename = image.get('filename', '')
        path = image.get('path', '')
        
        # Use relative path with images/ prefix for embedded images
        if use_relative:
            # Always use images/filename format for embedded images
            path = f"images/{filename}"
        elif base_path and path:
            # Fallback to computing relative path from base_path
            try:
                rel_path = Path(path).relative_to(base_path)
                path = str(rel_path)
            except ValueError:
                pass
        
        # Create alt text from filename
        alt_text = Path(filename).stem.replace('_', ' ').title()
        
        return f"![{alt_text}]({path})"
    
    def convert_page_to_markdown(
        self,
        text_data: Dict,
        tables: Optional[List[Dict]] = None,
        images: Optional[List[Dict]] = None,
        base_path: str = '',
        use_relative_images: bool = True
    ) -> str:
        """
        Convert a complete page to Markdown.
        
        Args:
            text_data: Text extraction data
            tables: Optional list of tables
            images: Optional list of images
            base_path: Base path for relative paths
            use_relative_images: Use relative paths with images/ prefix
            
        Returns:
            Complete Markdown for page
        """
        markdown_parts = []
        
        # Add page number comment
        page_num = text_data.get('page_number', 0)
        markdown_parts.append(f"\n<!-- Page {page_num + 1} -->\n")
        
        # Convert text
        text = text_data.get('text', '')
        blocks = text_data.get('blocks', [])
        
        if text:
            text_md = self.convert_text_to_markdown(text, blocks)
            markdown_parts.append(text_md)
        
        # Add tables
        if tables:
            for table in tables:
                if table.get('page_number') == page_num:
                    markdown_parts.append('\n')
                    table_md = self.convert_table_to_markdown(table)
                    markdown_parts.append(table_md)
                    markdown_parts.append('\n')
        
        # Add images
        if images:
            for image in images:
                if image.get('page_number') == page_num:
                    markdown_parts.append('\n')
                    image_md = self.convert_image_to_markdown(image, base_path, use_relative_images)
                    markdown_parts.append(image_md)
                    markdown_parts.append('\n')
        
        return '\n'.join(markdown_parts)
    
    def convert_document_to_markdown(
        self,
        pages_data: List[Dict],
        tables: Optional[List[Dict]] = None,
        images: Optional[List[Dict]] = None,
        metadata: Optional[Dict] = None,
        base_path: str = '',
        use_relative_images: bool = True
    ) -> str:
        """
        Convert entire document to Markdown.
        
        Args:
            pages_data: List of page text data
            tables: Optional list of all tables
            images: Optional list of all images
            metadata: Optional document metadata
            base_path: Base path for relative paths
            use_relative_images: Use relative paths with images/ prefix
            
        Returns:
            Complete Markdown document
        """
        markdown_parts = []
        
        # Add metadata as front matter if available
        if metadata:
            title = metadata.get('title', '')
            author = metadata.get('author', '')
            
            if title or author:
                markdown_parts.append('---')
                if title:
                    markdown_parts.append(f'title: {title}')
                if author:
                    markdown_parts.append(f'author: {author}')
                markdown_parts.append('---\n')
        
        # Convert each page
        for page_data in pages_data:
            page_md = self.convert_page_to_markdown(
                page_data,
                tables,
                images,
                base_path,
                use_relative_images
            )
            markdown_parts.append(page_md)
        
        # Join with proper spacing
        full_markdown = '\n'.join(markdown_parts)
        
        # Clean up excessive blank lines
        full_markdown = re.sub(r'\n{3,}', '\n\n', full_markdown)
        
        return full_markdown.strip() + '\n'

# Made with Bob
