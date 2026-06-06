"""
Model Loader Module
Handles singleton pattern for BERT model loading and management
Implements lazy loading for production efficiency
"""

import logging
import os
from typing import Optional
from functools import lru_cache

from .bert_email_detector import BERTEmailDetector

logger = logging.getLogger(__name__)


class ModelLoader:
    """Singleton model loader with lazy initialization"""
    
    _instance = None
    _email_detector = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize model loader"""
        if not self._initialized:
            self._initialized = True
            logger.info("ModelLoader initialized")
    
    @classmethod
    @lru_cache(maxsize=1)
    def get_email_detector(cls, model_path: Optional[str] = None) -> BERTEmailDetector:
        """
        Get or create email detector instance (lazy loading)
        
        Args:
            model_path: Path to fine-tuned BERT model
            
        Returns:
            BERTEmailDetector instance
        """
        if cls._email_detector is None:
            logger.info("Loading BERT email detector...")
            try:
                cls._email_detector = BERTEmailDetector(model_path)
                logger.info("Email detector loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load email detector: {str(e)}")
                raise
        
        return cls._email_detector
    
    @staticmethod
    def load_detectors(model_dir: str = None) -> dict:
        """
        Load all detector types
        
        Args:
            model_dir: Directory containing models
            
        Returns:
            Dictionary of detector instances
        """
        detectors = {}
        
        try:
            # Email detector
            email_model_path = None
            if model_dir and os.path.exists(model_dir):
                email_model_path = os.path.join(model_dir, 'email_detection', 'bert_model')
            
            detectors['email'] = ModelLoader().get_email_detector(email_model_path)
            
            # Message detector (same as email for now)
            detectors['message'] = detectors['email']
            
            logger.info("All detectors loaded successfully")
            return detectors
        
        except Exception as e:
            logger.error(f"Failed to load detectors: {str(e)}")
            raise
    
    @staticmethod
    def get_detector(detector_type: str = 'email', model_path: Optional[str] = None):
        """
        Get detector by type
        
        Args:
            detector_type: Type of detector ('email', 'message', etc.)
            model_path: Optional model path
            
        Returns:
            Detector instance
        """
        if detector_type in ['email', 'message']:
            return ModelLoader().get_email_detector(model_path)
        else:
            raise ValueError(f"Unknown detector type: {detector_type}")


def get_detector(detector_type: str = 'email', model_path: Optional[str] = None):
    """
    Convenience function to get detector
    
    Args:
        detector_type: Type of detector
        model_path: Optional model path
        
    Returns:
        Detector instance
    """
    return ModelLoader.get_detector(detector_type, model_path)
