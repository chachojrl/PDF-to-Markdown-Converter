"""
OCR extraction module for scanned PDFs.
"""

import cv2
import numpy as np
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from typing import Dict, List, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OCRExtractor:
    """Extract text from scanned PDF pages using OCR."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize OCR extractor.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.language = self.config.get('language', 'eng')
        self.confidence_threshold = self.config.get('confidence_threshold', 60)
        self.preprocessing = self.config.get('preprocessing', {})
        self.dpi = self.config.get('dpi', 300)
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Apply preprocessing based on config
            if self.preprocessing.get('denoise', True):
                gray = cv2.fastNlMeansDenoising(gray, h=10)
            
            if self.preprocessing.get('contrast_enhancement', True):
                # Apply adaptive histogram equalization
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                gray = clahe.apply(gray)
            
            # Apply adaptive thresholding
            binary = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Deskew if enabled
            if self.preprocessing.get('deskew', True):
                binary = self._deskew_image(binary)
            
            logger.debug("Image preprocessing complete")
            return binary
            
        except Exception as e:
            logger.warning(f"Error preprocessing image: {e}. Using original.")
            return image
    
    def _deskew_image(self, image: np.ndarray) -> np.ndarray:
        """
        Deskew image to correct rotation.
        
        Args:
            image: Input image
            
        Returns:
            Deskewed image
        """
        try:
            # Detect edges
            edges = cv2.Canny(image, 50, 150, apertureSize=3)
            
            # Detect lines using Hough transform
            lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
            
            if lines is None:
                return image
            
            # Calculate average angle
            angles = []
            for line in lines[:20]:  # Use first 20 lines
                rho, theta = line[0]
                angle = np.degrees(theta) - 90
                if -45 < angle < 45:
                    angles.append(angle)
            
            if not angles:
                return image
            
            median_angle = np.median(angles)
            
            # Rotate image if angle is significant
            if abs(median_angle) > 0.5:
                (h, w) = image.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                rotated = cv2.warpAffine(
                    image, M, (w, h),
                    flags=cv2.INTER_CUBIC,
                    borderMode=cv2.BORDER_REPLICATE
                )
                logger.debug(f"Image deskewed by {median_angle:.2f} degrees")
                return rotated
            
            return image
            
        except Exception as e:
            logger.warning(f"Error deskewing image: {e}")
            return image
    
    def extract_from_image(self, image: Image.Image) -> Dict:
        """
        Extract text from image using OCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Convert PIL Image to numpy array
            img_array = np.array(image)
            
            # Preprocess image
            processed = self.preprocess_image(img_array)
            
            # Perform OCR with detailed data
            ocr_data = pytesseract.image_to_data(
                processed,
                lang=self.language,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text and calculate average confidence
            text_parts = []
            confidences = []
            
            for i, conf in enumerate(ocr_data['conf']):
                if conf > 0:  # Valid confidence
                    text = ocr_data['text'][i].strip()
                    if text:
                        text_parts.append(text)
                        confidences.append(conf)
            
            full_text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            result = {
                'text': full_text,
                'confidence': avg_confidence,
                'word_count': len(text_parts),
                'meets_threshold': avg_confidence >= self.confidence_threshold
            }
            
            logger.debug(f"OCR extracted {len(full_text)} characters with {avg_confidence:.1f}% confidence")
            return result
            
        except Exception as e:
            logger.error(f"Error performing OCR: {e}")
            return {
                'text': '',
                'confidence': 0,
                'word_count': 0,
                'meets_threshold': False,
                'error': str(e)
            }
    
    def extract_from_pdf_page(self, pdf_path: str, page_num: int) -> Dict:
        """
        Extract text from a specific PDF page using OCR.
        
        Args:
            pdf_path: Path to PDF file
            page_num: Page number (0-indexed)
            
        Returns:
            Dictionary with extraction results
        """
        try:
            # Convert PDF page to image
            images = convert_from_path(
                pdf_path,
                dpi=self.dpi,
                first_page=page_num + 1,
                last_page=page_num + 1
            )
            
            if not images:
                logger.warning(f"No image generated for page {page_num}")
                return {
                    'page_number': page_num,
                    'text': '',
                    'confidence': 0,
                    'error': 'No image generated'
                }
            
            # Extract text from image
            result = self.extract_from_image(images[0])
            result['page_number'] = page_num
            
            return result
            
        except Exception as e:
            logger.error(f"Error extracting from PDF page {page_num}: {e}")
            return {
                'page_number': page_num,
                'text': '',
                'confidence': 0,
                'error': str(e)
            }
    
    def extract_from_pdf(self, pdf_path: str, page_range: Optional[tuple] = None) -> List[Dict]:
        """
        Extract text from PDF using OCR.
        
        Args:
            pdf_path: Path to PDF file
            page_range: Optional tuple (start, end) for page range
            
        Returns:
            List of page extraction results
        """
        results = []
        
        try:
            # Convert PDF to images
            if page_range:
                images = convert_from_path(
                    pdf_path,
                    dpi=self.dpi,
                    first_page=page_range[0] + 1,
                    last_page=page_range[1]
                )
                start_page = page_range[0]
            else:
                images = convert_from_path(pdf_path, dpi=self.dpi)
                start_page = 0
            
            logger.info(f"Processing {len(images)} pages with OCR")
            
            # Process each image
            for i, image in enumerate(images):
                page_num = start_page + i
                result = self.extract_from_image(image)
                result['page_number'] = page_num
                results.append(result)
                
                logger.info(f"OCR page {page_num}: {result['confidence']:.1f}% confidence")
            
            return results
            
        except Exception as e:
            logger.error(f"Error extracting from PDF with OCR: {e}")
            raise
    
    def get_ocr_languages(self) -> List[str]:
        """
        Get list of available Tesseract languages.
        
        Returns:
            List of language codes
        """
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception as e:
            logger.warning(f"Error getting OCR languages: {e}")
            return ['eng']

# Made with Bob
