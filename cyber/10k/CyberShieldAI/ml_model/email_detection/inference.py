"""
Inference Module
Handles API-level predictions and response formatting
Provides unified interface for email and message detection
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from .model_loader import ModelLoader

logger = logging.getLogger(__name__)


class EmailInference:
    """API-level inference handler for email phishing detection"""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize inference engine
        
        Args:
            model_path: Path to fine-tuned BERT model
        """
        self.detector = ModelLoader.get_detector('email', model_path)
        self.model_info = self.detector.get_model_info()
        logger.info(f"Inference engine initialized: {self.model_info}")
    
    def predict_email(self, email_content: str) -> Dict:
        """
        Predict if email is phishing
        
        Args:
            email_content: Email text content
            
        Returns:
            Standardized response dictionary
        """
        logger.info("Processing email prediction")
        
        try:
            # Get prediction from detector
            result = self.detector.predict(email_content)
            
            # Format response
            response = {
                'status': 'success',
                'timestamp': datetime.utcnow().isoformat(),
                'detection_type': 'email',
                'result': {
                    'label': result['prediction'],
                    'confidence': round(result['confidence'], 4),
                    'risk_score': result['risk_score'],
                    'risk_level': self._get_risk_level(result['risk_score']),
                    'explanation': result['explanation'],
                    'indicators': result['indicators'],
                },
                'model_info': {
                    'name': 'BERT',
                    'type': 'Transformer-based Classification'
                }
            }
            
            logger.info(f"Prediction: {result['prediction']} (confidence: {result['confidence']:.2%})")
            return response
        
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return {
                'status': 'error',
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e),
                'detection_type': 'email'
            }
    
    def predict_message(self, message_content: str) -> Dict:
        """
        Predict if SMS/message is phishing (uses same model as email)
        
        Args:
            message_content: Message text content
            
        Returns:
            Standardized response dictionary
        """
        logger.info("Processing message prediction")
        
        try:
            result = self.detector.predict(message_content)
            
            response = {
                'status': 'success',
                'timestamp': datetime.utcnow().isoformat(),
                'detection_type': 'message',
                'result': {
                    'label': result['prediction'],
                    'confidence': round(result['confidence'], 4),
                    'risk_score': result['risk_score'],
                    'risk_level': self._get_risk_level(result['risk_score']),
                    'explanation': result['explanation'],
                    'indicators': result['indicators'],
                },
                'model_info': {
                    'name': 'BERT',
                    'type': 'Transformer-based Classification'
                }
            }
            
            logger.info(f"Prediction: {result['prediction']} (confidence: {result['confidence']:.2%})")
            return response
        
        except Exception as e:
            logger.error(f"Message prediction failed: {str(e)}")
            return {
                'status': 'error',
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e),
                'detection_type': 'message'
            }
    
    def batch_predict_emails(self, emails: List[str]) -> List[Dict]:
        """
        Batch predict multiple emails
        
        Args:
            emails: List of email contents
            
        Returns:
            List of prediction responses
        """
        logger.info(f"Batch processing {len(emails)} emails")
        return [self.predict_email(email) for email in emails]
    
    def batch_predict_messages(self, messages: List[str]) -> List[Dict]:
        """
        Batch predict multiple messages
        
        Args:
            messages: List of message contents
            
        Returns:
            List of prediction responses
        """
        logger.info(f"Batch processing {len(messages)} messages")
        return [self.predict_message(msg) for msg in messages]
    
    @staticmethod
    def _get_risk_level(risk_score: int) -> str:
        """
        Determine risk level from score
        
        Args:
            risk_score: Risk score (0-100)
            
        Returns:
            Risk level string
        """
        if risk_score < 20:
            return 'LOW'
        elif risk_score < 40:
            return 'LOW_MEDIUM'
        elif risk_score < 60:
            return 'MEDIUM'
        elif risk_score < 80:
            return 'MEDIUM_HIGH'
        else:
            return 'HIGH'
    
    def get_model_stats(self) -> Dict:
        """Get model statistics"""
        return {
            'model_info': self.model_info,
            'loaded_at': datetime.utcnow().isoformat(),
            'status': 'ready'
        }


class MessageInference(EmailInference):
    """Specialized inference handler for SMS/message phishing detection"""
    
    def predict(self, message_content: str) -> Dict:
        """
        Predict message classification
        
        Args:
            message_content: Message text
            
        Returns:
            Prediction response
        """
        return self.predict_message(message_content)


def create_inference_engine(model_path: Optional[str] = None) -> EmailInference:
    """
    Factory function to create inference engine
    
    Args:
        model_path: Path to BERT model
        
    Returns:
        EmailInference instance
    """
    return EmailInference(model_path)
