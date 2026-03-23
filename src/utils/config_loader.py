"""
Configuration loader module for PDF to Markdown converter.
"""

import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ConfigLoader:
    """Load and manage configuration from YAML file."""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration loader.
        
        Args:
            config_path: Path to configuration file (default: config.yaml)
        """
        if config_path is None:
            config_path = "config.yaml"
        
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        try:
            if not self.config_path.exists():
                logger.warning(f"Config file not found: {self.config_path}. Using defaults.")
                self._load_defaults()
                return
            
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
            
            logger.info(f"Configuration loaded from {self.config_path}")
        except Exception as e:
            logger.error(f"Error loading config: {e}. Using defaults.")
            self._load_defaults()
    
    def _load_defaults(self) -> None:
        """Load default configuration."""
        self.config = {
            'pdf': {
                'dpi': 300,
                'max_pages': 1000
            },
            'ocr': {
                'language': 'eng',
                'confidence_threshold': 60,
                'preprocessing': {
                    'denoise': True,
                    'deskew': True,
                    'contrast_enhancement': True
                }
            },
            'images': {
                'extract': True,
                'max_width': 1200,
                'max_height': 1200,
                'format': 'png',
                'quality': 85
            },
            'markdown': {
                'heading_detection': 'font_size',
                'preserve_formatting': True,
                'table_format': 'github'
            },
            'verification': {
                'enabled': True,
                'thresholds': {
                    'character_diff_percent': 5.0,
                    'word_diff_percent': 3.0,
                    'text_similarity_min': 85.0,
                    'layout_similarity_min': 80.0
                },
                'generate_report': True
            },
            'output': {
                'directory': 'output',
                'markdown_subdir': 'markdown',
                'images_subdir': 'images',
                'reports_subdir': 'reports',
                'overwrite': False
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/pdf2md.log',
                'console': True,
                'format': '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s'
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key (supports nested keys with dot notation).
        
        Args:
            key: Configuration key (e.g., 'pdf.dpi' or 'ocr.language')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value by key (supports nested keys with dot notation).
        
        Args:
            key: Configuration key (e.g., 'pdf.dpi')
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self, path: Optional[str] = None) -> None:
        """
        Save configuration to YAML file.
        
        Args:
            path: Path to save configuration (default: original config path)
        """
        save_path = Path(path) if path else self.config_path
        
        try:
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)
            
            logger.info(f"Configuration saved to {save_path}")
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            raise
    
    def get_all(self) -> Dict[str, Any]:
        """
        Get all configuration as dictionary.
        
        Returns:
            Complete configuration dictionary
        """
        return self.config.copy()

# Made with Bob
