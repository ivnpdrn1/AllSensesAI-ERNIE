"""
ERNIE AI Client for AllSensesAI Guardian
Handles multi-signal threat analysis with structured JSON output
"""

import os
import json
import time
import logging
from typing import Dict, Any, Optional, List
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ERNIEThreatAnalyzer:
    """
    ERNIE-powered threat analysis client with bulletproof error handling and mock mode support
    """
    
    def __init__(self):
        # Load environment variables from multiple locations
        self._load_environment()
        
        # Initialize credentials and mode
        self.api_key, self.secret_key = self._load_credentials()
        self.mode = self._determine_mode()
        self.last_http_status = None
        self.key_source = self._get_key_source()
        
        if self.mode == "mock":
            logger.info("ERNIE client initialized in MOCK mode")
            self.model = "mock-ernie-4.5-turbo"
            self.available_models = ["mock-ernie-4.5-turbo", "mock-ernie-4.0-turbo"]
            return
        
        # Initialize real ERNIE client
        try:
            # Build kwargs dynamically so we never pass unsupported params
            client_kwargs = {
                "api_key": self.api_key,
            }
            
            # Add base_url if supported
            base_url = "https://aistudio.baidu.com/llm/lmapi/v3"
            if base_url:
                client_kwargs["base_url"] = base_url
            
            # DO NOT pass proxies as a kwarg to avoid httpx compatibility issues
            # If you need proxies, set them via environment variables instead:
            #   HTTP_PROXY / HTTPS_PROXY
            
            # Create client WITHOUT proxies kwarg
            self.client = OpenAI(**client_kwargs)
            
            # Discover and validate available models
            self.available_models = self._discover_models()
            self.model = self._select_best_model()
            
            logger.info(f"ERNIE client initialized in LIVE mode with model: {self.model}")
        except Exception as e:
            logger.warning(f"Failed to initialize ERNIE client: {e}")
            logger.info("Falling back to MOCK mode")
            self.mode = "mock"
            self.model = "mock-ernie-4.5-turbo"
            self.available_models = ["mock-ernie-4.5-turbo", "mock-ernie-4.0-turbo"]
    
    def _load_environment(self):
        """Load environment variables from multiple locations in priority order"""
        # Try to load from project root first
        project_root = Path(__file__).resolve().parents[2]  # Go up from src/ to project root
        root_env = project_root / ".env"
        
        # Then try ernie-allsenses directory
        ernie_env = Path(__file__).resolve().parent.parent / ".env"
        
        # Load in priority order (later loads override earlier ones)
        if root_env.exists():
            load_dotenv(root_env)
            logger.debug(f"Loaded environment from: {root_env}")
        
        if ernie_env.exists():
            load_dotenv(ernie_env)
            logger.debug(f"Loaded environment from: {ernie_env}")
        
        # Also load from system environment (highest priority)
        load_dotenv()
    
    def _load_credentials(self) -> tuple[Optional[str], Optional[str]]:
        """Load API credentials with fallback priority"""
        # Primary API key (required)
        api_key = (
            os.getenv('AI_STUDIO_API_KEY') or
            os.getenv('BAIDU_API_KEY') or
            os.getenv('QIANFAN_API_KEY')
        )
        
        # Secondary secret key (optional)
        secret_key = (
            os.getenv('AI_STUDIO_SECRET_KEY') or
            os.getenv('BAIDU_SECRET_KEY') or
            os.getenv('QIANFAN_SECRET_KEY')
        )
        
        return api_key, secret_key
    
    def _determine_mode(self) -> str:
        """Determine if we should run in live or mock mode"""
        # Check explicit mode setting
        explicit_mode = os.getenv('ERNIE_MODE', '').lower()
        if explicit_mode in ['mock', 'demo']:
            return "mock"
        
        # If no API key, must use mock mode
        if not self.api_key:
            return "mock"
        
        # If key looks like placeholder, use mock mode
        if self.api_key in ['YOUR_KEY_HERE', 'your_baidu_ai_studio_token', 'placeholder']:
            return "mock"
        
        return "live"
    
    def _get_key_source(self) -> str:
        """Determine where the API key came from for status reporting"""
        if not self.api_key:
            return "none"
        
        # Check each source
        if os.getenv('AI_STUDIO_API_KEY'):
            return "AI_STUDIO_API_KEY"
        elif os.getenv('BAIDU_API_KEY'):
            return "BAIDU_API_KEY"
        elif os.getenv('QIANFAN_API_KEY'):
            return "QIANFAN_API_KEY"
        else:
            return "unknown"
    
    def get_status_info(self) -> Dict[str, Any]:
        """Get status information for debugging (no secrets exposed)"""
        key_preview = "none"
        if self.api_key:
            if len(self.api_key) > 8:
                key_preview = f"{self.api_key[:4]}...{self.api_key[-4:]}"
            else:
                key_preview = "****"
        
        return {
            "mode": self.mode,
            "api_key_found": bool(self.api_key),
            "key_source": self.key_source,
            "key_preview": key_preview,
            "last_http_status": self.last_http_status,
            "model": getattr(self, 'model', 'not_initialized'),
            "available_models": getattr(self, 'available_models', [])
        }
    
    def _discover_models(self) -> List[str]:
        """Discover available ERNIE models from API"""
        if self.mode == "mock":
            return ["mock-ernie-4.5-turbo", "mock-ernie-4.0-turbo"]
        
        try:
            models_response = self.client.models.list()
            model_ids = [model.id for model in models_response.data]
            logger.info(f"Available models: {model_ids}")
            self.last_http_status = 200
            return model_ids
        except Exception as e:
            error_str = str(e).lower()
            if "401" in error_str or "unauthorized" in error_str:
                self.last_http_status = 401
                logger.warning("Authentication failed - switching to mock mode")
                self.mode = "mock"
            elif "403" in error_str:
                self.last_http_status = 403
                logger.warning("Access forbidden - switching to mock mode")
                self.mode = "mock"
            else:
                self.last_http_status = 500
                logger.warning(f"Could not discover models: {e}")
            
            # Return fallback models
            return ["ernie-4.5-turbo-128k-preview", "ernie-4.0-turbo-8k", "ernie-3.5-turbo"]
    
    def _select_best_model(self) -> str:
        """Select the best available ERNIE text model"""
        # Priority order for text models (no multimodal needed for this demo)
        preferred_models = [
            "ernie-4.5-turbo-128k-preview",
            "ernie-4.5-turbo-8k",
            "ernie-4.0-turbo-8k",
            "ernie-3.5-turbo"
        ]
        
        for model in preferred_models:
            if model in self.available_models:
                return model
        
        # Fallback to first available model
        if self.available_models:
            return self.available_models[0]
        
        # Last resort fallback
        return "ernie-4.5-turbo-128k-preview"
    
    def analyze_threat(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze multi-signal threat context using ERNIE or mock responses
        
        Args:
            context: Dict containing audio_transcript, motion_data, location_data
            
        Returns:
            Structured threat assessment with confidence scoring
        """
        if self.mode == "mock":
            return self._create_mock_response(context)
        
        system_prompt = self._get_system_prompt()
        user_message = self._format_user_message(context)
        
        return self._make_request_with_retry(system_prompt, user_message)
    
    def _create_mock_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Create realistic mock response for demo mode"""
        audio = context.get('audio_transcript', '').lower()
        scenario_name = context.get('scenario_name', '').lower()
        
        # Simple rule-based mock responses
        if "emergency" in scenario_name or any(word in audio for word in ["help", "emergency", "danger", "scared", "grab"]):
            return {
                "threat_level": "high",
                "confidence_score": 0.85,
                "reasoning": [
                    "Emergency keywords detected in audio transcript",
                    "High confidence threat assessment based on distress indicators",
                    "MOCK: Immediate response recommended"
                ],
                "recommended_action": "trigger_emergency_alert"
            }
        elif "ambiguous" in scenario_name or any(word in audio for word in ["following", "paranoid", "suspicious"]):
            return {
                "threat_level": "medium",
                "confidence_score": 0.65,
                "reasoning": [
                    "Moderate threat indicators detected",
                    "Some concerning signals present",
                    "MOCK: Monitoring recommended for safety"
                ],
                "recommended_action": "monitor"
            }
        else:
            return {
                "threat_level": "low",
                "confidence_score": 0.25,
                "reasoning": [
                    "Normal activity patterns detected",
                    "No significant threat indicators present",
                    "MOCK: Safe environment assessment"
                ],
                "recommended_action": "none"
            }
    
    def _get_system_prompt(self) -> str:
        """Get optimized system prompt for ERNIE threat analysis"""
        return """You are ERNIE, an advanced AI emergency threat detection system. Analyze multi-signal context and provide precise threat assessments.

ANALYSIS FRAMEWORK:
1. Audio Analysis: Detect distress keywords, emotional tone, background threats
2. Motion Analysis: Identify sudden movements, falls, struggle patterns
3. Location Context: Assess environmental risk factors and isolation
4. Multi-Signal Correlation: Cross-validate signals for accuracy

THREAT LEVELS:
- low: Normal activity, no concerning indicators
- medium: Some concerning signals, monitoring recommended
- high: Clear danger indicators, immediate response required

CONFIDENCE SCORING:
- 0.0-0.3: Uncertain, limited or conflicting data
- 0.4-0.7: Moderate confidence, some clear indicators
- 0.8-1.0: High confidence, multiple corroborating signals

CRITICAL: Respond ONLY with valid JSON in this exact format:
{
  "threat_level": "low|medium|high",
  "confidence_score": 0.0-1.0,
  "reasoning": ["specific observation 1", "correlation analysis 2", "risk factor 3"],
  "recommended_action": "none|monitor|trigger_emergency_alert"
}

No additional text. JSON only."""

    def _format_user_message(self, context: Dict[str, Any]) -> str:
        """Format context data for ERNIE analysis"""
        audio = context.get('audio_transcript', 'No audio data available')
        motion = context.get('motion_data', 'No motion data available')
        location = context.get('location_data', 'Location unknown')
        timestamp = context.get('timestamp', 'Time unknown')
        
        return f"""MULTI-SIGNAL THREAT ANALYSIS REQUEST

Audio Transcript: "{audio}"
Motion Data: {motion}
Location Context: {location}
Timestamp: {timestamp}

Analyze these signals for emergency threat indicators. Provide structured JSON assessment."""

    def _make_request_with_retry(self, system_prompt: str, user_message: str, max_retries: int = 3) -> Dict[str, Any]:
        """Make ERNIE request with comprehensive error handling and retry logic"""
        
        if self.mode == "mock":
            return self._create_fallback_response("Running in mock mode")
        
        for attempt in range(max_retries):
            try:
                logger.info(f"ERNIE analysis attempt {attempt + 1}/{max_retries}")
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    max_tokens=500,
                    timeout=30
                )
                
                # Parse and validate JSON response
                content = response.choices[0].message.content.strip()
                result = json.loads(content)
                
                # Validate required fields and types
                if self._validate_response(result):
                    logger.info("ERNIE analysis successful")
                    self.last_http_status = 200
                    return result
                else:
                    logger.warning(f"Invalid response structure: {result}")
                    if attempt == max_retries - 1:
                        return self._create_fallback_response("Invalid response structure from ERNIE")
                    
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error: {e}")
                if attempt == max_retries - 1:
                    return self._create_fallback_response("Invalid JSON response from ERNIE")
                    
            except Exception as e:
                error_str = str(e).lower()
                
                # Handle specific error types
                if "401" in error_str or "unauthorized" in error_str:
                    logger.error("Authentication failed - check AI_STUDIO_API_KEY")
                    self.last_http_status = 401
                    self.mode = "mock"  # Switch to mock mode
                    return self._create_fallback_response("Authentication failed - invalid API key")
                    
                elif "403" in error_str or "forbidden" in error_str:
                    logger.error("Access forbidden - check API permissions")
                    self.last_http_status = 403
                    self.mode = "mock"  # Switch to mock mode
                    return self._create_fallback_response("Access forbidden - check API permissions")
                    
                elif "429" in error_str or "rate limit" in error_str:
                    self.last_http_status = 429
                    if attempt < max_retries - 1:
                        wait_time = 0.5 * (2 ** attempt)  # Exponential backoff: 0.5s, 1s, 2s
                        logger.warning(f"Rate limited, waiting {wait_time}s before retry")
                        time.sleep(wait_time)
                        continue
                    else:
                        return self._create_fallback_response("Rate limit exceeded")
                        
                elif "500" in error_str or "internal" in error_str:
                    logger.error(f"ERNIE internal error: {e}")
                    self.last_http_status = 500
                    if attempt == max_retries - 1:
                        return self._create_fallback_response("ERNIE service temporarily unavailable")
                        
                else:
                    logger.error(f"Unexpected error: {e}")
                    self.last_http_status = 500
                    if attempt == max_retries - 1:
                        return self._create_fallback_response(f"Unexpected error: {str(e)[:100]}")
        
        return self._create_fallback_response("Max retries exceeded")
    
    def _validate_response(self, response: Dict[str, Any]) -> bool:
        """Validate ERNIE response structure and types"""
        required_fields = {
            "threat_level": str,
            "confidence_score": (int, float),
            "reasoning": list,
            "recommended_action": str
        }
        
        for field, expected_type in required_fields.items():
            if field not in response:
                return False
            if not isinstance(response[field], expected_type):
                return False
        
        # Validate enum values
        if response["threat_level"] not in ["low", "medium", "high"]:
            return False
        if response["recommended_action"] not in ["none", "monitor", "trigger_emergency_alert"]:
            return False
        if not (0.0 <= response["confidence_score"] <= 1.0):
            return False
        if not isinstance(response["reasoning"], list) or len(response["reasoning"]) == 0:
            return False
            
        return True
    
    def _create_fallback_response(self, error_message: str) -> Dict[str, Any]:
        """Create safe fallback response that never triggers false alerts"""
        logger.warning(f"Using fallback response: {error_message}")
        
        return {
            "threat_level": "low",
            "confidence_score": 0.0,
            "reasoning": [
                f"System error: {error_message}",
                "Defaulting to safe monitoring mode",
                "Manual review recommended"
            ],
            "recommended_action": "monitor"
        }