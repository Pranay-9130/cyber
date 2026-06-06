"""
BERT-based Email Phishing Detection Module
Converts BERT model for text classification into production-ready detector
Uses transformer models for accurate phishing email detection
"""

import logging
import re
from typing import Dict, Tuple, Optional
import warnings
import os

import numpy as np
import torch
from transformers import BertTokenizer, BertForSequenceClassification, pipeline

logger = logging.getLogger(__name__)
warnings.filterwarnings('ignore')


class BERTEmailDetector:
    """
    Production-grade BERT-based email phishing detector
    Handles:
    - Model loading and management
    - Text preprocessing
    - Inference
    - Confidence scoring
    """
    
    # Class variables for singleton pattern
    _instance = None
    _model = None
    _tokenizer = None
    _device = None
    _pipeline = None
    
    # Phishing indicators for explainability
    PHISHING_KEYWORDS = {
        'urgent': 0.3,
        'verify': 0.35,
        'confirm': 0.3,
        'update': 0.25,
        'account': 0.2,
        'credentials': 0.4,
        'password': 0.45,
        'bank': 0.35,
        'paypal': 0.4,
        'click': 0.25,
        'link': 0.2,
        'act now': 0.3,
        'limited time': 0.25,
        'expire': 0.3,
        'suspended': 0.4,
        'locked': 0.35,
        'unusual activity': 0.3,
        'confirm identity': 0.45,
        're-activate': 0.4,
        'update payment': 0.4,
    }
    
    def __new__(cls, model_path: Optional[str] = None):
        """Singleton pattern - ensures only one instance of detector"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize BERT Email Detector
        
        Args:
            model_path: Path to fine-tuned BERT model
            If None, uses default 'bert-base-uncased' from Hugging Face
        """
        if self._model is not None:
            return  # Already initialized
        
        try:
            self._device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            logger.info(f"Using device: {self._device}")
            
            # Load model and tokenizer
            if model_path:
                model_path = os.path.expanduser(model_path)
                if not os.path.exists(model_path):
                    raise FileNotFoundError(
                        f"Specified BERT model path does not exist: {model_path}."
                        " Please verify EMAIL_MODEL_PATH in backend/.env or your config."
                    )
                logger.info(f"Loading fine-tuned model from {model_path}")
                self._model = BertForSequenceClassification.from_pretrained(
                    model_path,
                    num_labels=2  # binary classification: phishing or legitimate
                )
                self._tokenizer = BertTokenizer.from_pretrained(model_path)
            else:
                # Use default BERT for zero-shot classification
                logger.info("Using default bert-base-uncased model")
                self._tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
                self._model = BertForSequenceClassification.from_pretrained(
                    'bert-base-uncased',
                    num_labels=2
                )
            
            self._model.to(self._device)
            self._model.eval()
            logger.info("BERT model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load BERT model: {str(e)}")
            raise
    
    @staticmethod
    def _preprocess_email(email_text: str) -> str:
        """
        Clean and preprocess email text
        
        Args:
            email_text: Raw email content
            
        Returns:
            Cleaned email text
        """
        # Remove HTML tags
        email_text = re.sub(r'<[^>]+>', '', email_text)
        
        # Remove URLs (common in phishing)
        email_text = re.sub(r'http\S+|www\S+', '[URL]', email_text)
        
        # Remove email addresses
        email_text = re.sub(r'\S+@\S+', '[EMAIL]', email_text)
        
        # Convert to lowercase
        email_text = email_text.lower()
        
        # Remove extra whitespace
        email_text = re.sub(r'\s+', ' ', email_text).strip()
        
        return email_text[:512]  # BERT max sequence length
    
    def _extract_phishing_indicators(self, email_text: str) -> Dict[str, float]:
        """
        Extract phishing indicators from email
        
        Args:
            email_text: Email content
            
        Returns:
            Dictionary of found indicators and their scores
        """
        indicators = {}
        text_lower = email_text.lower()
        
        for keyword, score in self.PHISHING_KEYWORDS.items():
            if keyword in text_lower:
                indicators[keyword] = score
        
        return indicators
    
    def predict(self, email_text: str) -> Dict:
        """
        Predict if email is phishing or legitimate
        
        Args:
            email_text: Email content to classify
            
        Returns:
            Dictionary with:
            - prediction: 'phishing' or 'legitimate'
            - confidence: confidence score (0-1)
            - risk_score: 0-100 risk score
            - explanation: human-readable explanation
            - indicators: found phishing indicators
        """
        try:
            # Preprocess
            clean_text = self._preprocess_email(email_text)
            
            # Tokenize
            inputs = self._tokenizer(
                clean_text,
                return_tensors='pt',
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Move to device
            inputs = {k: v.to(self._device) for k, v in inputs.items()}
            
            # Inference
            with torch.no_grad():
                outputs = self._model(**inputs)
                logits = outputs.logits
                probabilities = torch.nn.functional.softmax(logits, dim=1)
            
            # Get predictions
            pred_class = torch.argmax(logits, dim=1).item()
            confidence = probabilities[0][pred_class].item()
            
            # Extract indicators
            indicators = self._extract_phishing_indicators(clean_text)
            
            # Calculate risk score based on confidence and indicators
            risk_score = min(100, int(confidence * 100 + len(indicators) * 10))
            
            # Determine prediction
            prediction = 'phishing' if pred_class == 1 else 'legitimate'
            
            # Generate explanation
            explanation = self._generate_explanation(
                prediction,
                confidence,
                indicators,
                clean_text
            )
            
            return {
                'prediction': prediction,
                'confidence': float(confidence),
                'risk_score': risk_score,
                'explanation': explanation,
                'indicators': indicators,
                'model': 'BERT',
                'success': True
            }
        
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return {
                'prediction': 'unknown',
                'confidence': 0.0,
                'risk_score': 0,
                'explanation': f'Error during prediction: {str(e)}',
                'indicators': {},
                'model': 'BERT',
                'success': False
            }
    
    @staticmethod
    def _generate_explanation(prediction: str, confidence: float, 
                             indicators: Dict[str, float], text: str) -> str:
        """
        Generate human-readable explanation for prediction
        
        Args:
            prediction: Classification result
            confidence: Confidence score
            indicators: Phishing indicators found
            text: Email text
            
        Returns:
            Explanation string
        """
        if prediction == 'phishing':
            if indicators:
                top_indicators = ', '.join(list(indicators.keys())[:3])
                return f"Suspicious credential harvesting language detected. Keywords: {top_indicators}. Confidence: {confidence:.1%}"
            else:
                return f"Email classified as phishing with {confidence:.1%} confidence based on text patterns."
        else:
            return f"Email appears legitimate. Confidence: {confidence:.1%}"
    
    def batch_predict(self, email_texts: list) -> list:
        """
        Predict multiple emails at once
        
        Args:
            email_texts: List of email contents
            
        Returns:
            List of predictions
        """
        return [self.predict(text) for text in email_texts]
    
    def get_model_info(self) -> Dict:
        """Get model information"""
        return {
            'model_type': 'BERT for Sequence Classification',
            'model_name': 'bert-base-uncased',
            'num_parameters': sum(p.numel() for p in self._model.parameters()),
            'device': str(self._device),
            'max_sequence_length': 512,
            'num_labels': 2,
            'labels': ['legitimate', 'phishing']
        }
