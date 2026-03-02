import requests
import os
from typing import Dict, Optional
from abc import ABC, abstractmethod


class AIDetectionService(ABC):
    """Abstract base class for AI detection services"""
    
    @abstractmethod
    def detect(self, text: str) -> Dict:
        """Detect AI-generated content in text"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the service is available/configured"""
        pass


class GPTZeroDetector(AIDetectionService):
    """
    Integration with GPTZero API for AI text detection.
    Get API key from: https://gptzero.me/
    """
    
    API_URL = "https://api.gptzero.me/v2/predict/text"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get('GPTZERO_API_KEY')
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def detect(self, text: str) -> Dict:
        """
        Detect AI content using GPTZero API.
        
        Args:
            text: Text to analyze
            
        Returns:
            Detection results with AI probability
        """
        if not self.is_available():
            return {
                'error': 'GPTZero API key not configured',
                'service': 'gptzero',
                'available': False
            }
        
        try:
            headers = {
                'Content-Type': 'application/json',
                'x-api-key': self.api_key
            }
            
            payload = {
                'document': text
            }
            
            response = requests.post(
                self.API_URL,
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Parse GPTZero response
            documents = data.get('documents', [{}])
            doc = documents[0] if documents else {}
            
            return {
                'service': 'gptzero',
                'available': True,
                'ai_probability': round(doc.get('completely_generated_prob', 0) * 100, 2),
                'mixed_probability': round(doc.get('average_generated_prob', 0) * 100, 2),
                'is_ai_generated': doc.get('completely_generated_prob', 0) > 0.5,
                'sentences_analyzed': len(doc.get('sentences', [])),
                'classification': doc.get('class_probabilities', {}),
                'raw_response': doc
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'service': 'gptzero',
                'error': str(e),
                'available': True,
                'ai_probability': None
            }


class DeepSeekDetector(AIDetectionService):
    """
    Integration with DeepSeek API for AI text detection.
    This uses DeepSeek's chat API to analyze text.
    """
    
    API_URL = "https://api.deepseek.com/v1/chat/completions"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get('DEEPSEEK_API_KEY')
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def detect(self, text: str) -> Dict:
        """
        Analyze text using DeepSeek API to detect AI-generated content.
        
        Args:
            text: Text to analyze
            
        Returns:
            Detection results
        """
        if not self.is_available():
            return {
                'error': 'DeepSeek API key not configured',
                'service': 'deepseek',
                'available': False
            }
        
        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_key}'
            }
            
            # Truncate text if too long
            analysis_text = text[:4000] if len(text) > 4000 else text
            
            prompt = f"""Analyze the following text and determine if it appears to be AI-generated or human-written. 
Consider these factors:
1. Writing style consistency
2. Sentence structure variation
3. Use of transitional phrases
4. Repetitive patterns
5. Natural voice and personality

Provide your analysis in this exact JSON format:
{{"ai_probability": <0-100>, "confidence": "<low/medium/high>", "indicators": ["<list of reasons>"], "classification": "<ai_generated/human_written/mixed>"}}

Text to analyze:
{analysis_text}"""

            payload = {
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'system', 'content': 'You are an expert AI text detection system. Respond only with valid JSON.'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.1,
                'max_tokens': 500
            }
            
            response = requests.post(
                self.API_URL,
                json=payload,
                headers=headers,
                timeout=60
            )
            response.raise_for_status()
            
            data = response.json()
            content = data.get('choices', [{}])[0].get('message', {}).get('content', '{}')
            
            # Parse the JSON response
            import json
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                # Try to extract JSON from the response
                import re
                json_match = re.search(r'\{[^{}]*\}', content)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    result = {'ai_probability': 50, 'error': 'Could not parse response'}
            
            return {
                'service': 'deepseek',
                'available': True,
                'ai_probability': result.get('ai_probability', 50),
                'confidence': result.get('confidence', 'medium'),
                'indicators': result.get('indicators', []),
                'classification': result.get('classification', 'unknown'),
                'is_ai_generated': result.get('ai_probability', 50) > 60
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'service': 'deepseek',
                'error': str(e),
                'available': True,
                'ai_probability': None
            }


class OpenAIDetector(AIDetectionService):
    """
    Use OpenAI API for AI text detection analysis.
    """
    
    API_URL = "https://api.openai.com/v1/chat/completions"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def detect(self, text: str) -> Dict:
        """
        Analyze text using OpenAI API to detect AI-generated content.
        """
        if not self.is_available():
            return {
                'error': 'OpenAI API key not configured',
                'service': 'openai',
                'available': False
            }
        
        try:
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_key}'
            }
            
            analysis_text = text[:4000] if len(text) > 4000 else text
            
            prompt = f"""Analyze the following text for signs of AI generation. Rate from 0-100 how likely it is AI-generated.

Respond in this exact JSON format:
{{"ai_probability": <0-100>, "confidence": "<low/medium/high>", "indicators": ["reason1", "reason2"], "classification": "<ai_generated/human_written/mixed>"}}

Text:
{analysis_text}"""

            payload = {
                'model': 'gpt-3.5-turbo',
                'messages': [
                    {'role': 'system', 'content': 'You are an AI text detection expert. Respond only with valid JSON.'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.1,
                'max_tokens': 500
            }
            
            response = requests.post(
                self.API_URL,
                json=payload,
                headers=headers,
                timeout=60
            )
            response.raise_for_status()
            
            data = response.json()
            content = data.get('choices', [{}])[0].get('message', {}).get('content', '{}')
            
            import json
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{[^{}]*\}', content)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    result = {'ai_probability': 50}
            
            return {
                'service': 'openai',
                'available': True,
                'ai_probability': result.get('ai_probability', 50),
                'confidence': result.get('confidence', 'medium'),
                'indicators': result.get('indicators', []),
                'classification': result.get('classification', 'unknown'),
                'is_ai_generated': result.get('ai_probability', 50) > 60
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'service': 'openai',
                'error': str(e),
                'available': True,
                'ai_probability': None
            }


class CombinedAIDetector:
    """
    Combines multiple AI detection services for more accurate results.
    Falls back to local detection if no external APIs are available.
    """
    
    def __init__(self, local_detector=None):
        """
        Args:
            local_detector: PlagiarismDetector instance for local AI detection
        """
        self.local_detector = local_detector
        self.services = {
            'gptzero': GPTZeroDetector(),
            'deepseek': DeepSeekDetector(),
            'openai': OpenAIDetector(),
        }
    
    def get_available_services(self) -> Dict[str, bool]:
        """Get status of all detection services"""
        return {name: svc.is_available() for name, svc in self.services.items()}
    
    def detect(self, text: str, services: list = None, use_local: bool = True) -> Dict:
        """
        Detect AI content using multiple services.
        
        Args:
            text: Text to analyze
            services: List of services to use (None = use all available)
            use_local: Also run local detection
            
        Returns:
            Combined detection results
        """
        results = {
            'text_length': len(text),
            'word_count': len(text.split()),
            'services_used': [],
            'service_results': {},
            'combined_probability': None,
            'is_ai_generated': None
        }
        
        probabilities = []
        
        # Run local detection first
        if use_local and self.local_detector:
            local_result = self.local_detector.detect_ai_generated(text)
            results['local_detection'] = local_result
            results['services_used'].append('local')
            if local_result.get('ai_probability') is not None:
                probabilities.append(('local', local_result['ai_probability'], 0.3))  # 30% weight
        
        # Run external services
        services_to_use = services or list(self.services.keys())
        
        for service_name in services_to_use:
            service = self.services.get(service_name)
            if service and service.is_available():
                result = service.detect(text)
                results['service_results'][service_name] = result
                results['services_used'].append(service_name)
                
                if result.get('ai_probability') is not None:
                    # External services get higher weight
                    weight = 0.7 / len([s for s in services_to_use if self.services.get(s, {}).is_available() if hasattr(self.services.get(s, {}), 'is_available') and self.services[s].is_available()])
                    probabilities.append((service_name, result['ai_probability'], weight))
        
        # Calculate weighted average
        if probabilities:
            total_weight = sum(w for _, _, w in probabilities)
            if total_weight > 0:
                weighted_sum = sum(prob * (weight / total_weight) for _, prob, weight in probabilities)
                results['combined_probability'] = round(weighted_sum, 2)
                results['is_ai_generated'] = weighted_sum > 50
        elif use_local and self.local_detector:
            # Fall back to local only
            local_result = self.local_detector.detect_ai_generated(text)
            results['combined_probability'] = local_result.get('ai_probability', 0)
            results['is_ai_generated'] = local_result.get('is_ai_generated', False)
        
        return results
    
    def detect_with_service(self, text: str, service_name: str) -> Dict:
        """
        Detect using a specific service.
        
        Args:
            text: Text to analyze
            service_name: Name of service to use
            
        Returns:
            Detection result from that service
        """
        service = self.services.get(service_name)
        if not service:
            return {'error': f'Unknown service: {service_name}'}
        
        if not service.is_available():
            return {'error': f'Service {service_name} is not configured'}
        
        return service.detect(text)
