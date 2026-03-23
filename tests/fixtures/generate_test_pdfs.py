#!/usr/bin/env python3
"""
Generate test PDF fixtures for testing the PDF-2-MD converter.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from PIL import Image as PILImage
import os

# Ensure fixtures directory exists
FIXTURES_DIR = os.path.dirname(os.path.abspath(__file__))


def generate_simple_text_pdf():
    """Generate a simple PDF with text content."""
    filename = os.path.join(FIXTURES_DIR, "simple_text.pdf")
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30
    )
    story.append(Paragraph("Simple Text Document", title_style))
    story.append(Spacer(1, 12))
    
    # Headings and paragraphs
    story.append(Paragraph("Introduction", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "This is a simple test PDF document with basic text content. "
        "It contains multiple paragraphs, headings, and formatting to test "
        "the text extraction capabilities of the PDF-2-MD converter.",
        styles['Normal']
    ))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Main Content", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
        "Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. "
        "Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris.",
        styles['Normal']
    ))
    story.append(Spacer(1, 12))
    
    # Lists
    story.append(Paragraph("Key Features:", styles['Heading3']))
    story.append(Spacer(1, 6))
    for item in ["Feature one", "Feature two", "Feature three"]:
        story.append(Paragraph(f"• {item}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    story.append(Paragraph("Conclusion", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "This document serves as a test fixture for validating text extraction "
        "and conversion to Markdown format.",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_table_pdf():
    """Generate a PDF with tables."""
    filename = os.path.join(FIXTURES_DIR, "with_tables.pdf")
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    story.append(Paragraph("Document with Tables", styles['Heading1']))
    story.append(Spacer(1, 20))
    
    # Simple table
    story.append(Paragraph("Sales Data", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    data = [
        ['Product', 'Q1', 'Q2', 'Q3', 'Q4'],
        ['Widget A', '$1,200', '$1,500', '$1,800', '$2,100'],
        ['Widget B', '$900', '$1,100', '$1,300', '$1,500'],
        ['Widget C', '$1,500', '$1,600', '$1,700', '$1,800'],
        ['Total', '$3,600', '$4,200', '$4,800', '$5,400']
    ]
    
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Another table
    story.append(Paragraph("Employee Information", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    data2 = [
        ['Name', 'Department', 'Role'],
        ['John Doe', 'Engineering', 'Senior Developer'],
        ['Jane Smith', 'Marketing', 'Manager'],
        ['Bob Johnson', 'Sales', 'Representative']
    ]
    
    table2 = Table(data2)
    table2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table2)
    
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_image_pdf():
    """Generate a PDF with images."""
    filename = os.path.join(FIXTURES_DIR, "with_images.pdf")
    
    # Create a simple test image
    img_path = os.path.join(FIXTURES_DIR, "test_image.png")
    img = PILImage.new('RGB', (200, 200), color='blue')
    img.save(img_path)
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    story.append(Paragraph("Document with Images", styles['Heading1']))
    story.append(Spacer(1, 20))
    
    story.append(Paragraph("Sample Image", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Below is a test image:", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Add image
    img_obj = Image(img_path, width=2*inch, height=2*inch)
    story.append(img_obj)
    story.append(Spacer(1, 12))
    
    story.append(Paragraph(
        "This image should be extracted and referenced in the Markdown output.",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_scanned_pdf():
    """Generate a PDF simulating a scanned document (image-based)."""
    filename = os.path.join(FIXTURES_DIR, "scanned_document.pdf")
    
    # Create an image with text (simulating scanned page)
    img = PILImage.new('RGB', (2480, 3508), color='white')  # A4 at 300 DPI
    img_path = os.path.join(FIXTURES_DIR, "scanned_page.png")
    img.save(img_path)
    
    c = canvas.Canvas(filename, pagesize=A4)
    
    # Add image as full page (no extractable text)
    c.drawImage(img_path, 0, 0, width=A4[0], height=A4[1])
    
    c.showPage()
    c.save()
    
    print(f"✓ Generated: {filename}")


def generate_mixed_content_pdf():
    """Generate a PDF with mixed content (text, tables, images)."""
    filename = os.path.join(FIXTURES_DIR, "mixed_content.pdf")
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    story.append(Paragraph("Mixed Content Document", styles['Heading1']))
    story.append(Spacer(1, 20))
    
    # Text section
    story.append(Paragraph("Overview", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "This document contains a mix of different content types including "
        "text, tables, and images to thoroughly test the converter.",
        styles['Normal']
    ))
    story.append(Spacer(1, 20))
    
    # Table section
    story.append(Paragraph("Data Summary", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    data = [
        ['Metric', 'Value', 'Status'],
        ['Accuracy', '95%', 'Good'],
        ['Speed', '2.5s', 'Excellent'],
        ['Coverage', '88%', 'Good']
    ]
    
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Image section
    img_path = os.path.join(FIXTURES_DIR, "test_image.png")
    if os.path.exists(img_path):
        story.append(Paragraph("Visual Reference", styles['Heading2']))
        story.append(Spacer(1, 12))
        img_obj = Image(img_path, width=1.5*inch, height=1.5*inch)
        story.append(img_obj)
        story.append(Spacer(1, 12))
    
    # More text
    story.append(Paragraph("Conclusion", styles['Heading2']))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "This mixed content document tests the converter's ability to handle "
        "multiple content types in a single document.",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✓ Generated: {filename}")


def generate_empty_pdf():
    """Generate an empty PDF."""
    filename = os.path.join(FIXTURES_DIR, "empty.pdf")
    
    c = canvas.Canvas(filename, pagesize=letter)
    c.showPage()
    c.save()
    
    print(f"✓ Generated: {filename}")


def generate_multipage_pdf():
    """Generate a multi-page PDF."""
    filename = os.path.join(FIXTURES_DIR, "multipage.pdf")
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    for page_num in range(1, 4):
        story.append(Paragraph(f"Page {page_num}", styles['Heading1']))
        story.append(Spacer(1, 20))
        story.append(Paragraph(
            f"This is the content of page {page_num}. "
            f"It contains some text to test multi-page extraction.",
            styles['Normal']
        ))
        
        if page_num < 3:
            story.append(PageBreak())
    
    doc.build(story)
    print(f"✓ Generated: {filename}")


if __name__ == '__main__':
    print("Generating test PDF fixtures...")
    print("-" * 50)
    
    generate_simple_text_pdf()
    generate_table_pdf()
    generate_image_pdf()
    generate_scanned_pdf()
    generate_mixed_content_pdf()
    generate_empty_pdf()
    generate_multipage_pdf()
    
    print("-" * 50)
    print("✓ All test PDFs generated successfully!")

# Made with Bob
