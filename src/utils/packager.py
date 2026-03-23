"""
Packaging utilities for creating ZIP archives of converted documents.
"""

import zipfile
import shutil
from pathlib import Path
from typing import Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Packager:
    """Handle packaging of converted documents into ZIP archives."""
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize packager.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.compression = getattr(
            zipfile,
            self.config.get('zip_compression', 'ZIP_DEFLATED'),
            zipfile.ZIP_DEFLATED
        )
    
    def create_zip(
        self,
        source_dir: str,
        output_zip: str,
        archive_name: Optional[str] = None
    ) -> str:
        """
        Create ZIP archive from directory.
        
        Args:
            source_dir: Directory containing files to archive
            output_zip: Path to output ZIP file
            archive_name: Name of root directory in archive (default: source dir name)
            
        Returns:
            Path to created ZIP file
        """
        source_path = Path(source_dir)
        output_path = Path(output_zip)
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source directory not found: {source_dir}")
        
        # Use source directory name if archive_name not provided
        if archive_name is None:
            archive_name = source_path.name
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Creating ZIP archive: {output_zip}")
        
        try:
            with zipfile.ZipFile(output_path, 'w', self.compression) as zipf:
                # Walk through source directory
                for file_path in source_path.rglob('*'):
                    if file_path.is_file():
                        # Calculate relative path from source
                        rel_path = file_path.relative_to(source_path)
                        # Add to archive with root directory name
                        archive_path = Path(archive_name) / rel_path
                        zipf.write(file_path, archive_path)
                        logger.debug(f"Added to ZIP: {archive_path}")
            
            logger.info(f"ZIP archive created successfully: {output_zip}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error creating ZIP archive: {e}")
            raise
    
    def create_document_package(
        self,
        markdown_file: str,
        images_dir: str,
        output_zip: str,
        document_name: Optional[str] = None
    ) -> str:
        """
        Create ZIP package for a converted document.
        
        Args:
            markdown_file: Path to Markdown file
            images_dir: Path to images directory
            output_zip: Path to output ZIP file
            document_name: Name for the document package (default: from markdown filename)
            
        Returns:
            Path to created ZIP file
        """
        md_path = Path(markdown_file)
        img_path = Path(images_dir)
        
        if not md_path.exists():
            raise FileNotFoundError(f"Markdown file not found: {markdown_file}")
        
        # Determine document name
        if document_name is None:
            document_name = md_path.stem
        
        # Create temporary directory structure
        import tempfile
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir) / document_name
            temp_path.mkdir(parents=True, exist_ok=True)
            
            # Copy markdown file
            md_dest = temp_path / md_path.name
            shutil.copy2(md_path, md_dest)
            logger.debug(f"Copied markdown: {md_dest}")
            
            # Copy images directory if it exists
            if img_path.exists() and img_path.is_dir():
                img_dest = temp_path / "images"
                shutil.copytree(img_path, img_dest)
                logger.debug(f"Copied images directory: {img_dest}")
            
            # Create ZIP from temporary structure
            return self.create_zip(str(temp_path.parent), output_zip, document_name)
    
    def extract_zip(self, zip_path: str, output_dir: str) -> str:
        """
        Extract ZIP archive to directory.
        
        Args:
            zip_path: Path to ZIP file
            output_dir: Directory to extract to
            
        Returns:
            Path to extraction directory
        """
        zip_file = Path(zip_path)
        output_path = Path(output_dir)
        
        if not zip_file.exists():
            raise FileNotFoundError(f"ZIP file not found: {zip_path}")
        
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Extracting ZIP archive: {zip_path}")
        
        try:
            with zipfile.ZipFile(zip_file, 'r') as zipf:
                zipf.extractall(output_path)
            
            logger.info(f"ZIP archive extracted to: {output_dir}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error extracting ZIP archive: {e}")
            raise
    
    def list_zip_contents(self, zip_path: str) -> list:
        """
        List contents of ZIP archive.
        
        Args:
            zip_path: Path to ZIP file
            
        Returns:
            List of file paths in archive
        """
        zip_file = Path(zip_path)
        
        if not zip_file.exists():
            raise FileNotFoundError(f"ZIP file not found: {zip_path}")
        
        try:
            with zipfile.ZipFile(zip_file, 'r') as zipf:
                return zipf.namelist()
        
        except Exception as e:
            logger.error(f"Error reading ZIP archive: {e}")
            raise

# Made with Bob