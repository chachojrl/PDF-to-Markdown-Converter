"""
Unit tests for Markdown converter module.
"""

import pytest
from src.converters.markdown_converter import MarkdownConverter


class TestMarkdownConverter:
    """Test cases for MarkdownConverter class."""
    
    def test_initialization(self):
        """Test MarkdownConverter initialization."""
        config = {
            'heading_detection': 'font_size',
            'preserve_formatting': True,
            'table_format': 'github'
        }
        converter = MarkdownConverter(config)
        
        assert converter.config == config
        assert converter.heading_detection == 'font_size'
        assert converter.preserve_formatting is True
        assert converter.table_format == 'github'
    
    def test_initialization_with_defaults(self):
        """Test MarkdownConverter initialization with defaults."""
        converter = MarkdownConverter()
        
        assert converter.config == {}
        assert converter.heading_detection == 'font_size'
        assert converter.preserve_formatting is True
    
    def test_convert_simple_text(self, markdown_converter):
        """Test converting simple text to Markdown."""
        text = "This is a simple paragraph.\nThis is another line."
        
        result = markdown_converter.convert_text_to_markdown(text)
        
        assert isinstance(result, str)
        assert len(result) > 0
        assert "simple paragraph" in result
    
    def test_convert_empty_text(self, markdown_converter):
        """Test converting empty text."""
        result = markdown_converter.convert_text_to_markdown("")
        
        assert result == ""
    
    def test_convert_text_with_blocks(self, markdown_converter, sample_text_data):
        """Test converting text with formatting blocks."""
        text = sample_text_data['text']
        blocks = sample_text_data['blocks']
        
        result = markdown_converter.convert_text_to_markdown(text, blocks)
        
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_is_list_item(self, markdown_converter):
        """Test list item detection."""
        assert markdown_converter._is_list_item("• Item one") is True
        assert markdown_converter._is_list_item("- Item two") is True
        assert markdown_converter._is_list_item("1. Numbered item") is True
        assert markdown_converter._is_list_item("Regular text") is False
    
    def test_format_list_item(self, markdown_converter):
        """Test list item formatting."""
        result = markdown_converter._format_list_item("• Item text")
        assert result.startswith("- ")
        assert "Item text" in result
        
        result = markdown_converter._format_list_item("1. Numbered")
        assert "Numbered" in result
    
    def test_is_heading(self, markdown_converter):
        """Test heading detection."""
        # Large font size should be heading
        assert markdown_converter._is_heading(20, False, "Title") is True
        
        # Bold and short should be heading
        assert markdown_converter._is_heading(12, True, "Short Title") is True
        
        # Normal text should not be heading
        assert markdown_converter._is_heading(12, False, "This is a long paragraph of normal text") is False
    
    def test_determine_heading_level(self, markdown_converter):
        """Test heading level determination."""
        assert markdown_converter._determine_heading_level(24) == 1
        assert markdown_converter._determine_heading_level(20) == 2
        assert markdown_converter._determine_heading_level(18) == 3
        assert markdown_converter._determine_heading_level(16) == 4
        assert markdown_converter._determine_heading_level(14) == 5
        assert markdown_converter._determine_heading_level(12) == 6
    
    def test_apply_inline_formatting(self, markdown_converter):
        """Test inline formatting application."""
        # Test with bold spans
        spans = [{'text': 'Bold text', 'flags': 16}]  # Bold flag
        result = markdown_converter._apply_inline_formatting('Bold text', spans)
        assert '**' in result
        
        # Test with italic spans
        spans = [{'text': 'Italic text', 'flags': 2}]  # Italic flag
        result = markdown_converter._apply_inline_formatting('Italic text', spans)
        assert '*' in result
    
    def test_convert_table_to_markdown(self, markdown_converter, sample_table_data):
        """Test table conversion to Markdown."""
        result = markdown_converter.convert_table_to_markdown(sample_table_data)
        
        assert isinstance(result, str)
        assert '|' in result  # Markdown table syntax
        assert 'Header 1' in result
        assert 'Row 1 Col 1' in result
        # Should have separator line
        assert '---' in result or '----' in result
    
    def test_convert_empty_table(self, markdown_converter):
        """Test converting empty table."""
        empty_table = {'data': [], 'num_cols': 0}
        result = markdown_converter.convert_table_to_markdown(empty_table)
        
        assert result == ""
    
    def test_convert_table_with_different_row_lengths(self, markdown_converter):
        """Test table with inconsistent row lengths."""
        table = {
            'data': [
                ['A', 'B', 'C'],
                ['1', '2'],  # Shorter row
                ['X', 'Y', 'Z']
            ],
            'num_cols': 3,
            'has_header': True
        }
        
        result = markdown_converter.convert_table_to_markdown(table)
        
        assert isinstance(result, str)
        assert '|' in result
    
    def test_convert_image_to_markdown(self, markdown_converter, sample_image_data):
        """Test image conversion to Markdown."""
        result = markdown_converter.convert_image_to_markdown(sample_image_data)
        
        assert isinstance(result, str)
        assert result.startswith('![')
        assert '](' in result
        assert sample_image_data['path'] in result
    
    def test_convert_image_with_relative_path(self, markdown_converter, sample_image_data, temp_output_dir):
        """Test image conversion with relative path."""
        result = markdown_converter.convert_image_to_markdown(
            sample_image_data,
            base_path=str(temp_output_dir)
        )
        
        assert isinstance(result, str)
        assert result.startswith('![')
    
    def test_convert_page_to_markdown(self, markdown_converter, sample_text_data):
        """Test converting complete page to Markdown."""
        result = markdown_converter.convert_page_to_markdown(sample_text_data)
        
        assert isinstance(result, str)
        assert '<!-- Page 1 -->' in result
        assert len(result) > 0
    
    def test_convert_page_with_tables(self, markdown_converter, sample_text_data, sample_table_data):
        """Test converting page with tables."""
        result = markdown_converter.convert_page_to_markdown(
            sample_text_data,
            tables=[sample_table_data]
        )
        
        assert isinstance(result, str)
        assert '|' in result  # Should contain table
    
    def test_convert_page_with_images(self, markdown_converter, sample_text_data, sample_image_data):
        """Test converting page with images."""
        result = markdown_converter.convert_page_to_markdown(
            sample_text_data,
            images=[sample_image_data]
        )
        
        assert isinstance(result, str)
        assert '![' in result  # Should contain image
    
    def test_convert_document_to_markdown(self, markdown_converter, sample_text_data):
        """Test converting entire document to Markdown."""
        pages_data = [sample_text_data]
        
        result = markdown_converter.convert_document_to_markdown(pages_data)
        
        assert isinstance(result, str)
        assert len(result) > 0
        assert result.endswith('\n')
    
    def test_convert_document_with_metadata(self, markdown_converter, sample_text_data):
        """Test converting document with metadata."""
        pages_data = [sample_text_data]
        metadata = {
            'title': 'Test Document',
            'author': 'Test Author'
        }
        
        result = markdown_converter.convert_document_to_markdown(
            pages_data,
            metadata=metadata
        )
        
        assert isinstance(result, str)
        assert '---' in result  # Front matter
        assert 'title: Test Document' in result
        assert 'author: Test Author' in result
    
    def test_convert_document_with_all_elements(
        self,
        markdown_converter,
        sample_text_data,
        sample_table_data,
        sample_image_data
    ):
        """Test converting document with text, tables, and images."""
        pages_data = [sample_text_data]
        tables = [sample_table_data]
        images = [sample_image_data]
        metadata = {'title': 'Complete Document'}
        
        result = markdown_converter.convert_document_to_markdown(
            pages_data,
            tables=tables,
            images=images,
            metadata=metadata
        )
        
        assert isinstance(result, str)
        assert 'title: Complete Document' in result
        assert '|' in result  # Table
        assert '![' in result  # Image
    
    def test_convert_multipage_document(self, markdown_converter):
        """Test converting multi-page document."""
        pages_data = [
            {
                'page_number': 0,
                'text': 'Page 1 content',
                'blocks': [],
                'has_text': True
            },
            {
                'page_number': 1,
                'text': 'Page 2 content',
                'blocks': [],
                'has_text': True
            }
        ]
        
        result = markdown_converter.convert_document_to_markdown(pages_data)
        
        assert '<!-- Page 1 -->' in result
        assert '<!-- Page 2 -->' in result
        assert 'Page 1 content' in result
        assert 'Page 2 content' in result
    
    def test_excessive_blank_lines_cleanup(self, markdown_converter):
        """Test that excessive blank lines are cleaned up."""
        pages_data = [
            {
                'page_number': 0,
                'text': 'Line 1\n\n\n\n\nLine 2',
                'blocks': [],
                'has_text': True
            }
        ]
        
        result = markdown_converter.convert_document_to_markdown(pages_data)
        
        # Should not have more than 2 consecutive newlines
        assert '\n\n\n' not in result
    
    def test_convert_blocks_to_markdown(self, markdown_converter):
        """Test converting text blocks with formatting."""
        blocks = [
            {
                'type': 'text',
                'lines': [
                    {
                        'text': 'Sample heading',
                        'spans': [
                            {
                                'text': 'Sample heading',
                                'size': 20,
                                'flags': 16  # Bold
                            }
                        ]
                    }
                ]
            }
        ]
        
        result = markdown_converter._convert_blocks_to_markdown(blocks)
        
        assert isinstance(result, list)
        assert len(result) > 0
        # Should detect as heading
        assert any('#' in line for line in result)


class TestMarkdownFormatting:
    """Test cases for Markdown formatting edge cases."""
    
    def test_special_characters_in_text(self, markdown_converter):
        """Test handling of special characters."""
        text = "Text with *asterisks* and _underscores_ and [brackets]"
        
        result = markdown_converter.convert_text_to_markdown(text)
        
        assert isinstance(result, str)
        # Should preserve special characters
        assert '*' in result or 'asterisks' in result
    
    def test_unicode_characters(self, markdown_converter):
        """Test handling of Unicode characters."""
        text = "Text with émojis 🎉 and spëcial çharacters"
        
        result = markdown_converter.convert_text_to_markdown(text)
        
        assert isinstance(result, str)
        assert 'émojis' in result or 'mojis' in result
    
    def test_very_long_lines(self, markdown_converter):
        """Test handling of very long lines."""
        text = "A" * 1000  # Very long line
        
        result = markdown_converter.convert_text_to_markdown(text)
        
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_mixed_list_types(self, markdown_converter):
        """Test handling of mixed list types."""
        text = """
        • Bullet item
        1. Numbered item
        - Another bullet
        2. Another number
        """
        
        result = markdown_converter.convert_text_to_markdown(text)
        
        assert isinstance(result, str)
        assert '-' in result or '•' in result

# Made with Bob
