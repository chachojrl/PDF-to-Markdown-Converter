"""
Image extraction module for PDFs.
"""

import fitz  # PyMuPDF
from PIL import Image
import io
from pathlib import Path
from typing import Dict, List, Optional
from src.utils.logger import get_logger
from src.utils.file_handler import FileHandler

logger = get_logger(__name__)


class ImageExtractor:
    """Extract and process images from PDF pages."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize image extractor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.extract_images = self.config.get('extract', True)
        self.max_width = self.config.get('max_width', 1200)
        self.max_height = self.config.get('max_height', 1200)
        self.output_format = self.config.get('format', 'png')
        self.quality = self.config.get('quality', 85)
    
    def extract_from_page(self, page: fitz.Page, output_dir: str, page_num: int, use_subdirectory: bool = False) -> List[Dict]:
        """
        Extract images from a PDF page.
        
        Args:
            page: PyMuPDF page object
            output_dir: Directory to save images
            page_num: Page number
            use_subdirectory: Save images in 'images' subdirectory
            
        Returns:
            List of extracted image information
        """
        if not self.extract_images:
            return []
        
        images = []
        
        # Determine actual output directory
        actual_output_dir = output_dir
        if use_subdirectory:
            actual_output_dir = str(Path(output_dir) / "images")
        
        try:
            # Get list of images on page
            image_list = page.get_images()
            
            for img_index, img_info in enumerate(image_list):
                try:
                    xref = img_info[0]
                    
                    # Extract image
                    base_image = page.parent.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    # Create unique filename
                    filename = f"page_{page_num + 1}_img_{img_index + 1}.{self.output_format}"
                    
                    # Process and save image
                    image_path = self._process_and_save_image(
                        image_bytes,
                        actual_output_dir,
                        filename,
                        image_ext
                    )
                    
                    if image_path:
                        images.append({
                            'page_number': page_num,
                            'image_index': img_index,
                            'filename': filename,
                            'path': image_path,
                            'original_format': image_ext
                        })
                        
                        logger.debug(f"Extracted image: {filename}")
                
                except Exception as e:
                    logger.warning(f"Error extracting image {img_index} from page {page_num}: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error extracting images from page {page_num}: {e}")
        
        return images
    
    def _process_and_save_image(
        self,
        image_bytes: bytes,
        output_dir: str,
        filename: str,
        original_format: str
    ) -> Optional[str]:
        """
        Process and save image with optimization.
        
        Args:
            image_bytes: Image binary data
            output_dir: Output directory
            filename: Output filename
            original_format: Original image format
            
        Returns:
            Path to saved image or None if failed
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert CMYK to RGB if necessary
            if image.mode == 'CMYK':
                image = image.convert('RGB')
            
            # Resize if too large
            if image.width > self.max_width or image.height > self.max_height:
                image.thumbnail((self.max_width, self.max_height), Image.Resampling.LANCZOS)
                logger.debug(f"Resized image to {image.width}x{image.height}")
            
            # Ensure output directory exists
            FileHandler.ensure_directory(output_dir)
            
            # Save image
            output_path = Path(output_dir) / filename
            
            if self.output_format.lower() in ['jpg', 'jpeg']:
                image.save(output_path, 'JPEG', quality=self.quality, optimize=True)
            elif self.output_format.lower() == 'png':
                image.save(output_path, 'PNG', optimize=True)
            else:
                image.save(output_path)
            
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error processing image {filename}: {e}")
            return None
    
    def extract_from_pdf(
        self,
        pdf_path: str,
        output_dir: str,
        page_range: Optional[tuple] = None
    ) -> List[Dict]:
        """
        Extract images from entire PDF or page range.
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save images
            page_range: Optional tuple (start, end) for page range
            
        Returns:
            List of all extracted images
        """
        all_images = []
        
        try:
            with fitz.open(pdf_path) as doc:
                start = page_range[0] if page_range else 0
                end = page_range[1] if page_range else len(doc)
                
                for page_num in range(start, min(end, len(doc))):
                    page = doc[page_num]
                    page_images = self.extract_from_page(page, output_dir, page_num)
                    all_images.extend(page_images)
                
                logger.info(f"Extracted {len(all_images)} images from PDF")
        
        except Exception as e:
            logger.error(f"Error extracting images from PDF: {e}")
            raise
        
        return all_images
    
    def get_image_info(self, image_path: str) -> Dict:
        """
        Get information about an image file.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with image information
        """
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode,
                    'size_bytes': Path(image_path).stat().st_size
                }
        except Exception as e:
            logger.error(f"Error getting image info: {e}")
            return {}
    
    def optimize_image(self, image_path: str, output_path: Optional[str] = None) -> bool:
        """
        Optimize an existing image file.
        
        Args:
            image_path: Path to input image
            output_path: Path to output image (overwrites input if None)
            
        Returns:
            True if successful
        """
        try:
            if output_path is None:
                output_path = image_path
            
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode in ['RGBA', 'P']:
                    img = img.convert('RGB')
                
                # Save optimized
                if self.output_format.lower() in ['jpg', 'jpeg']:
                    img.save(output_path, 'JPEG', quality=self.quality, optimize=True)
                else:
                    img.save(output_path, 'PNG', optimize=True)
            
            logger.debug(f"Optimized image: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error optimizing image: {e}")
            return False
    
    def create_thumbnail(self, image_path: str, output_path: str, size: tuple = (200, 200)) -> bool:
        """
        Create thumbnail from image.
        
        Args:
            image_path: Path to input image
            output_path: Path to output thumbnail
            size: Thumbnail size (width, height)
            
        Returns:
            True if successful
        """
        try:
            with Image.open(image_path) as img:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                img.save(output_path)
            
            logger.debug(f"Created thumbnail: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating thumbnail: {e}")
            return False

# Made with Bob
