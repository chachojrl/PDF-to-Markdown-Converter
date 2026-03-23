"""
File handling utilities for PDF to Markdown converter.
"""

import os
import shutil
from pathlib import Path
from typing import Optional, List
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FileHandler:
    """Handle file operations for the converter."""
    
    @staticmethod
    def ensure_directory(path: str) -> Path:
        """
        Ensure directory exists, create if it doesn't.
        
        Args:
            path: Directory path
            
        Returns:
            Path object
        """
        dir_path = Path(path)
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Directory ensured: {dir_path}")
        return dir_path
    
    @staticmethod
    def validate_pdf(pdf_path: str) -> bool:
        """
        Validate that file exists and is a PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if valid PDF file
        """
        path = Path(pdf_path)
        
        if not path.exists():
            logger.error(f"File not found: {pdf_path}")
            return False
        
        if not path.is_file():
            logger.error(f"Not a file: {pdf_path}")
            return False
        
        if path.suffix.lower() != '.pdf':
            logger.error(f"Not a PDF file: {pdf_path}")
            return False
        
        return True
    
    @staticmethod
    def get_unique_filename(directory: str, base_name: str, extension: str) -> str:
        """
        Generate unique filename by appending number if file exists.
        
        Args:
            directory: Target directory
            base_name: Base filename without extension
            extension: File extension (with or without dot)
            
        Returns:
            Unique filename
        """
        if not extension.startswith('.'):
            extension = f'.{extension}'
        
        dir_path = Path(directory)
        filename = f"{base_name}{extension}"
        filepath = dir_path / filename
        
        if not filepath.exists():
            return filename
        
        # Append number to make unique
        counter = 1
        while True:
            filename = f"{base_name}_{counter}{extension}"
            filepath = dir_path / filename
            if not filepath.exists():
                return filename
            counter += 1
    
    @staticmethod
    def save_image(image_data: bytes, output_dir: str, filename: str) -> str:
        """
        Save image data to file.
        
        Args:
            image_data: Image binary data
            output_dir: Output directory
            filename: Image filename
            
        Returns:
            Path to saved image
        """
        try:
            dir_path = FileHandler.ensure_directory(output_dir)
            filepath = dir_path / filename
            
            with open(filepath, 'wb') as f:
                f.write(image_data)
            
            logger.debug(f"Image saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving image {filename}: {e}")
            raise
    
    @staticmethod
    def read_file(filepath: str, encoding: str = 'utf-8') -> str:
        """
        Read text file content.
        
        Args:
            filepath: Path to file
            encoding: File encoding
            
        Returns:
            File content as string
        """
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading file {filepath}: {e}")
            raise
    
    @staticmethod
    def write_file(filepath: str, content: str, encoding: str = 'utf-8') -> None:
        """
        Write content to text file.
        
        Args:
            filepath: Path to file
            content: Content to write
            encoding: File encoding
        """
        try:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(filepath, 'w', encoding=encoding) as f:
                f.write(content)
            
            logger.debug(f"File written: {filepath}")
        except Exception as e:
            logger.error(f"Error writing file {filepath}: {e}")
            raise
    
    @staticmethod
    def get_file_size(filepath: str) -> int:
        """
        Get file size in bytes.
        
        Args:
            filepath: Path to file
            
        Returns:
            File size in bytes
        """
        return Path(filepath).stat().st_size
    
    @staticmethod
    def clean_directory(directory: str, pattern: str = "*") -> None:
        """
        Clean directory by removing files matching pattern.
        
        Args:
            directory: Directory to clean
            pattern: File pattern to match (default: all files)
        """
        try:
            dir_path = Path(directory)
            if not dir_path.exists():
                return
            
            for item in dir_path.glob(pattern):
                if item.is_file():
                    item.unlink()
                    logger.debug(f"Removed file: {item}")
            
            logger.info(f"Directory cleaned: {directory}")
        except Exception as e:
            logger.error(f"Error cleaning directory {directory}: {e}")
            raise
    
    @staticmethod
    def copy_file(src: str, dst: str) -> None:
        """
        Copy file from source to destination.
        
        Args:
            src: Source file path
            dst: Destination file path
        """
        try:
            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            logger.debug(f"File copied: {src} -> {dst}")
        except Exception as e:
            logger.error(f"Error copying file {src} to {dst}: {e}")
            raise
    
    @staticmethod
    def get_relative_path(filepath: str, base_dir: str) -> str:
        """
        Get relative path from base directory.
        
        Args:
            filepath: File path
            base_dir: Base directory
            
        Returns:
            Relative path
        """
        try:
            return str(Path(filepath).relative_to(base_dir))
        except ValueError:
            # If not relative, return absolute path
            return str(Path(filepath).absolute())

# Made with Bob
