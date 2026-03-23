#!/usr/bin/env python3
"""
PDF to Markdown Converter - Main CLI Script

A robust Python script that converts PDF files to Markdown format with
comprehensive quality verification.
"""

import sys
import click
import tempfile
import shutil
from pathlib import Path
from tqdm import tqdm

from src.utils.logger import setup_logger
from src.utils.config_loader import ConfigLoader
from src.utils.file_handler import FileHandler
from src.utils.packager import Packager
from src.pdf_analyzer import PDFAnalyzer
from src.extractors.text_extractor import TextExtractor
from src.extractors.ocr_extractor import OCRExtractor
from src.extractors.table_extractor import TableExtractor
from src.extractors.image_extractor import ImageExtractor
from src.converters.markdown_converter import MarkdownConverter
from src.verifiers.quality_verifier import QualityVerifier


@click.command()
@click.argument('input_pdf', type=click.Path(exists=True))
@click.argument('output_md', type=click.Path(), required=False)
@click.option('-o', '--output-dir', type=click.Path(), default='output',
              help='Output directory [default: ./output]')
@click.option('-c', '--config', type=click.Path(), default='config.yaml',
              help='Configuration file [default: config.yaml]')
@click.option('--no-ocr', is_flag=True, help='Disable OCR processing')
@click.option('--no-images', is_flag=True, help='Skip image extraction')
@click.option('--no-verify', is_flag=True, help='Skip quality verification')
@click.option('--language', default='eng', help='OCR language code [default: eng]')
@click.option('--dpi', type=int, default=300, help='Image resolution for OCR [default: 300]')
@click.option('--verbose', is_flag=True, help='Enable verbose logging')
@click.option('--quiet', is_flag=True, help='Suppress console output')
@click.option('--report', is_flag=True, help='Generate detailed verification report')
@click.option('--pages', help='Page range to process (e.g., "1-5,10,15-20")')
@click.option('--zip/--no-zip', default=None, help='Create ZIP archive of output [default: from config]')
@click.option('--keep-temp', is_flag=True, help='Keep temporary files after creating ZIP')
def main(input_pdf, output_md, output_dir, config, no_ocr, no_images, no_verify,
         language, dpi, verbose, quiet, report, pages, zip, keep_temp):
    """
    Convert PDF to Markdown with quality verification.
    
    INPUT_PDF: Path to input PDF file (required)
    
    OUTPUT_MD: Path to output Markdown file (optional, auto-generated if not provided)
    """
    
    # Load configuration
    config_loader = ConfigLoader(config)
    
    # Override config with CLI options
    if no_ocr:
        config_loader.set('ocr.enabled', False)
    if no_images:
        config_loader.set('images.extract', False)
    if no_verify:
        config_loader.set('verification.enabled', False)
    if language:
        config_loader.set('ocr.language', language)
    if dpi:
        config_loader.set('pdf.dpi', dpi)
    
    # Handle ZIP options
    create_zip = zip if zip is not None else config_loader.get('output.create_zip', True)
    keep_temp_files = keep_temp or config_loader.get('output.keep_temp_files', False)
    
    # Setup logging
    log_level = 'DEBUG' if verbose else config_loader.get('logging.level', 'INFO')
    log_file = config_loader.get('logging.file', 'logs/pdf2md.log')
    console_logging = not quiet and config_loader.get('logging.console', True)
    
    logger = setup_logger(
        'pdf2md',
        log_file=log_file,
        level=log_level,
        console=console_logging
    )
    
    try:
        logger.info("=" * 60)
        logger.info("PDF to Markdown Converter")
        logger.info("=" * 60)
        
        # Validate input PDF
        if not FileHandler.validate_pdf(input_pdf):
            click.echo(f"Error: Invalid PDF file: {input_pdf}", err=True)
            sys.exit(1)
        
        pdf_name = Path(input_pdf).stem
        
        # Determine if we're using temporary directory for ZIP creation
        use_temp_dir = create_zip
        temp_dir_obj = None
        working_dir = output_dir
        
        if use_temp_dir:
            # Create temporary directory for processing
            temp_dir_obj = tempfile.TemporaryDirectory()
            working_dir = str(Path(temp_dir_obj.name) / pdf_name)
            logger.info(f"Using temporary directory: {working_dir}")
        
        # Determine output paths
        if not output_md:
            if use_temp_dir:
                output_md = f"{working_dir}/{pdf_name}.md"
            else:
                output_md = f"{output_dir}/{config_loader.get('output.markdown_subdir')}/{pdf_name}.md"
        
        # Set images directory - use subdirectory structure for ZIP
        if use_temp_dir:
            images_dir = working_dir  # Images will be saved in images/ subdirectory
        else:
            images_dir = f"{output_dir}/{config_loader.get('output.images_subdir')}"
        
        reports_dir = f"{output_dir}/{config_loader.get('output.reports_subdir')}"
        
        # Create output directories
        FileHandler.ensure_directory(str(Path(output_md).parent))
        if not use_temp_dir:
            FileHandler.ensure_directory(images_dir)
        FileHandler.ensure_directory(reports_dir)
        
        logger.info(f"Input PDF: {input_pdf}")
        logger.info(f"Output Markdown: {output_md}")
        if create_zip:
            logger.info(f"ZIP mode enabled - using temporary directory")
        
        # Parse page range if provided
        page_range = parse_page_range(pages) if pages else None
        
        # Phase 1: Analyze PDF
        click.echo("\n📄 Analyzing PDF...")
        with PDFAnalyzer(input_pdf) as analyzer:
            analysis = analyzer.analyze()
            processing_plan = analyzer.get_processing_plan()
        
        logger.info(f"PDF Analysis: {analysis['content_type']}, {analysis['page_count']} pages")
        click.echo(f"   Content Type: {analysis['content_type']}")
        click.echo(f"   Pages: {analysis['page_count']}")
        click.echo(f"   Estimated Time: {processing_plan['estimated_time']}")
        
        # Phase 2: Extract Content
        click.echo("\n📝 Extracting content...")
        
        all_pages_data = []
        all_tables = []
        all_images = []
        pdf_full_text = ""
        
        # Initialize extractors
        text_extractor = TextExtractor(config_loader.get('markdown'))
        ocr_extractor = OCRExtractor({
            'language': language,
            'dpi': dpi,
            **config_loader.get('ocr')
        })
        table_extractor = TableExtractor()
        image_extractor = ImageExtractor(config_loader.get('images'))
        
        # Determine pages to process
        total_pages = analysis['page_count']
        if page_range:
            pages_to_process = page_range
        else:
            pages_to_process = range(total_pages)
        
        # Process pages with progress bar
        with tqdm(total=len(list(pages_to_process)), desc="Processing pages", disable=quiet) as pbar:
            for page_num in pages_to_process:
                # Extract text
                if processing_plan['use_text_extraction']:
                    page_data = text_extractor.extract_from_pdf(input_pdf, (page_num, page_num + 1))
                    if page_data:
                        all_pages_data.extend(page_data)
                        pdf_full_text += page_data[0].get('text', '') + '\n'
                
                # Extract with OCR if needed
                if processing_plan['use_ocr'] and not no_ocr:
                    ocr_result = ocr_extractor.extract_from_pdf_page(input_pdf, page_num)
                    if ocr_result.get('meets_threshold', False):
                        # Merge or use OCR text
                        if not all_pages_data or page_num >= len(all_pages_data):
                            all_pages_data.append({
                                'page_number': page_num,
                                'text': ocr_result['text'],
                                'blocks': []
                            })
                        pdf_full_text += ocr_result['text'] + '\n'
                
                # Extract tables
                if processing_plan['extract_tables']:
                    page_tables = table_extractor.extract_from_page(input_pdf, page_num)
                    all_tables.extend(page_tables)
                
                # Extract images
                if processing_plan['extract_images'] and not no_images:
                    import fitz
                    with fitz.open(input_pdf) as doc:
                        page = doc[page_num]
                        page_images = image_extractor.extract_from_page(
                            page, images_dir, page_num, use_subdirectory=use_temp_dir
                        )
                        all_images.extend(page_images)
                
                pbar.update(1)
        
        logger.info(f"Extracted {len(all_pages_data)} pages, {len(all_tables)} tables, {len(all_images)} images")
        click.echo(f"   ✓ Extracted {len(all_pages_data)} pages")
        click.echo(f"   ✓ Found {len(all_tables)} tables")
        click.echo(f"   ✓ Extracted {len(all_images)} images")
        
        # Phase 3: Convert to Markdown
        click.echo("\n🔄 Converting to Markdown...")
        
        converter = MarkdownConverter(config_loader.get('markdown'))
        
        markdown_content = converter.convert_document_to_markdown(
            all_pages_data,
            all_tables,
            all_images,
            analysis.get('metadata'),
            base_path=str(Path(output_md).parent),
            use_relative_images=use_temp_dir
        )
        
        # Save Markdown file
        FileHandler.write_file(output_md, markdown_content)
        logger.info(f"Markdown saved: {output_md}")
        click.echo(f"   ✓ Saved to: {output_md}")
        
        # Phase 4: Quality Verification
        if not no_verify and config_loader.get('verification.enabled', True):
            click.echo("\n✅ Verifying quality...")
            
            verifier = QualityVerifier(config_loader.get('verification'))
            
            verification_report = verifier.verify_conversion(
                input_pdf,
                output_md,
                pdf_full_text,
                markdown_content,
                {
                    'table_count': len(all_tables),
                    'image_count': len(all_images)
                }
            )
            
            # Display results
            score = verification_report['overall_score']
            passed = verification_report['passed']
            
            click.echo(f"   Overall Score: {score:.1f}%")
            click.echo(f"   Status: {'✓ PASSED' if passed else '✗ FAILED'}")
            
            if verification_report['warnings']:
                click.echo(f"   Warnings: {len(verification_report['warnings'])}")
                for warning in verification_report['warnings'][:3]:
                    click.echo(f"     - {warning}")
            
            if verification_report['errors']:
                click.echo(f"   Errors: {len(verification_report['errors'])}")
                for error in verification_report['errors'][:3]:
                    click.echo(f"     - {error}")
            
            # Save report if requested
            if report or config_loader.get('verification.generate_report', True):
                report_path = f"{reports_dir}/{Path(input_pdf).stem}_report.json"
                verifier.save_report(verification_report, report_path)
                click.echo(f"   Report saved: {report_path}")
        
        # Phase 5: Create ZIP package if enabled
        final_output_path = output_md
        if create_zip:
            click.echo("\n📦 Creating ZIP package...")
            
            try:
                packager = Packager(config_loader.get('output'))
                
                # Determine ZIP output path
                zip_filename = f"{pdf_name}_converted.zip"
                zip_output_path = f"{output_dir}/{zip_filename}"
                
                # Create ZIP from temporary directory
                packager.create_zip(
                    source_dir=working_dir,
                    output_zip=zip_output_path,
                    archive_name=pdf_name
                )
                
                click.echo(f"   ✓ ZIP created: {zip_output_path}")
                logger.info(f"ZIP package created: {zip_output_path}")
                
                final_output_path = zip_output_path
                
                # Clean up temporary directory if not keeping
                if temp_dir_obj and not keep_temp_files:
                    temp_dir_obj.cleanup()
                    logger.info("Temporary files cleaned up")
                elif keep_temp_files:
                    # Copy temp files to output directory for preservation
                    preserved_dir = f"{output_dir}/{pdf_name}_files"
                    if Path(preserved_dir).exists():
                        shutil.rmtree(preserved_dir)
                    shutil.copytree(working_dir, preserved_dir)
                    click.echo(f"   ✓ Temporary files preserved: {preserved_dir}")
                    logger.info(f"Temporary files preserved: {preserved_dir}")
                    if temp_dir_obj:
                        temp_dir_obj.cleanup()
            
            except Exception as e:
                click.echo(f"   ⚠️  Warning: Failed to create ZIP: {e}", err=True)
                logger.error(f"Failed to create ZIP package: {e}", exc_info=True)
                # Clean up temp directory on error
                if temp_dir_obj:
                    temp_dir_obj.cleanup()
        
        # Success
        click.echo("\n" + "=" * 60)
        click.echo("✨ Conversion completed successfully!")
        if create_zip:
            click.echo(f"📦 Output: {final_output_path}")
        else:
            click.echo(f"📄 Output: {final_output_path}")
        click.echo("=" * 60)
        
        logger.info("Conversion completed successfully")
        
    except KeyboardInterrupt:
        click.echo("\n\n⚠️  Conversion interrupted by user", err=True)
        logger.warning("Conversion interrupted by user")
        # Clean up temporary directory if it exists
        if 'temp_dir_obj' in locals() and temp_dir_obj:
            temp_dir_obj.cleanup()
        sys.exit(1)
    
    except Exception as e:
        click.echo(f"\n\n❌ Error: {str(e)}", err=True)
        logger.error(f"Conversion failed: {e}", exc_info=True)
        # Clean up temporary directory if it exists
        if 'temp_dir_obj' in locals() and temp_dir_obj:
            temp_dir_obj.cleanup()
        sys.exit(1)


def parse_page_range(pages_str: str) -> list:
    """
    Parse page range string into list of page numbers.
    
    Args:
        pages_str: Page range string (e.g., "1-5,10,15-20")
        
    Returns:
        List of page numbers (0-indexed)
    """
    page_numbers = []
    
    for part in pages_str.split(','):
        part = part.strip()
        if '-' in part:
            start, end = part.split('-')
            start = int(start.strip()) - 1  # Convert to 0-indexed
            end = int(end.strip())
            page_numbers.extend(range(start, end))
        else:
            page_numbers.append(int(part.strip()) - 1)  # Convert to 0-indexed
    
    return sorted(set(page_numbers))


if __name__ == '__main__':
    main()

# Made with Bob
