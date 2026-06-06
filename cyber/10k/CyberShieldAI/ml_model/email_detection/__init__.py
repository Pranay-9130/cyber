"""Email Detection Package"""

from .bert_email_detector import BERTEmailDetector
from .model_loader import ModelLoader, get_detector
from .inference import EmailInference, MessageInference, create_inference_engine

__all__ = [
    'BERTEmailDetector',
    'ModelLoader',
    'get_detector',
    'EmailInference',
    'MessageInference',
    'create_inference_engine'
]
