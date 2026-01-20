"""
Gemini4Free Wrapper for Project Aegis
Allows n8n workflows to use Gemini4Free instead of real Gemini API
"""

import json
import logging
import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime
import httpx

logger = logging.getLogger(__name__)


@dataclass
class GeminiMessage:
    """Message structure for Gemini API"""
    role: str
    content: str


@dataclass
class GeminiRequest:
    """Request structure for Gemini API"""
    model: str
    messages: List[GeminiMessage]
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    stream: bool = False


@dataclass
class GeminiResponse:
    """Response structure from Gemini API"""
    id: str
    model: str
    content: str
    finish_reason: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class Gemini4FreeWrapper:
    """
    Wrapper that allows using Gemini4Free instead of real Gemini API
    Compatible with n8n's Google PaLM Chat node format
    """
    
    def __init__(self, base_url: str = "http://gemini4free:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = httpx.AsyncClient(timeout=120.0)
        logger.info(f"Initialized Gemini4Free wrapper with base URL: {self.base_url}")
    
    async def generate_content(
        self,
        prompt: str,
        model: str = "gemini-1.5-pro",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        """
        Generate content using Gemini4Free service
        
        Args:
            prompt: The input prompt
            model: Model to use (gemini-1.5-pro, gemini-1.5-flash, etc.)
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            
        Returns:
            Generated text content
        """
        try:
            # Prepare messages in OpenAI format
            messages = [
                {"role": "user", "content": prompt}
            ]
            
            # Prepare request payload
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "stream": False  # Always non-streaming for simplicity
            }
            
            if max_tokens:
                payload["max_tokens"] = max_tokens
            
            # Make request to Gemini4Free
            url = f"{self.base_url}/v1/chat/completions"
            
            logger.debug(f"Making request to {url} with payload: {json.dumps(payload, indent=2)}")
            
            response = await self.session.post(url, json=payload)
            
            if response.status_code != 200:
                logger.error(f"Gemini4Free request failed: {response.status_code} - {response.text}")
                raise Exception(f"Gemini4Free request failed: {response.status_code} - {response.text}")
            
            # Parse response
            result = response.json()
            logger.debug(f"Response from Gemini4Free: {json.dumps(result, indent=2)}")
            
            # Extract content from response
            if "choices" in result and len(result["choices"]) > 0:
                content = result["choices"][0]["message"]["content"]
                return content
            else:
                logger.error("No choices in response")
                raise Exception("No choices in Gemini4Free response")
                
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise
    
    async def generate_content_native(
        self,
        contents: List[Dict[str, Any]],
        model: str = "gemini-1.5-pro",
        generation_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate content using Gemini native API format
        
        Args:
            contents: Gemini native format contents
            model: Model to use
            generation_config: Generation configuration
            
        Returns:
            Gemini native format response
        """
        try:
            # Prepare request payload in Gemini native format
            payload = {
                "contents": contents
            }
            
            if generation_config:
                payload["generationConfig"] = generation_config
            
            # Make request to Gemini4Free native endpoint
            url = f"{self.base_url}/v1beta/models/{model}:generateContent"
            
            logger.debug(f"Making native request to {url}")
            
            response = await self.session.post(url, json=payload)
            
            if response.status_code != 200:
                logger.error(f"Gemini4Free native request failed: {response.status_code} - {response.text}")
                raise Exception(f"Gemini4Free native request failed: {response.status_code} - {response.text}")
            
            # Return native Gemini response
            result = response.json()
            logger.debug(f"Native response from Gemini4Free: {json.dumps(result, indent=2)}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating native content: {e}")
            raise
    
    async def check_health(self) -> bool:
        """Check if Gemini4Free service is healthy"""
        try:
            url = f"{self.base_url}/health"
            response = await self.session.get(url, timeout=5.0)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def list_models(self) -> List[str]:
        """List available models"""
        try:
            url = f"{self.base_url}/v1/models"
            response = await self.session.get(url)
            
            if response.status_code == 200:
                result = response.json()
                if "data" in result:
                    return [model["id"] for model in result["data"]]
            
            # Fallback model list
            return [
                "gemini-2.5-pro",
                "gemini-2.5-flash", 
                "gemini-2.0-flash",
                "gemini-1.5-pro",
                "gemini-1.5-flash"
            ]
            
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            # Return fallback models
            return [
                "gemini-2.5-pro",
                "gemini-2.5-flash",
                "gemini-2.0-flash", 
                "gemini-1.5-pro",
                "gemini-1.5-flash"
            ]


class GeminiAPIAdapter:
    """
    Adapter that makes Gemini4Free compatible with n8n's Google PaLM Chat node
    This adapter intercepts requests and routes them to Gemini4Free instead of real API
    """
    
    def __init__(self):
        self.wrapper = Gemini4FreeWrapper()
        self.logger = logging.getLogger(__name__)
    
    async def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Process chat completion request through Gemini4Free
        Compatible with n8n's Google PaLM Chat node format
        """
        try:
            # Extract the last user message as prompt
            user_messages = [msg for msg in messages if msg.get("role") == "user"]
            if not user_messages:
                raise ValueError("No user message found")
            
            prompt = user_messages[-1]["content"]
            
            # Generate content using Gemini4Free
            content = await self.wrapper.generate_content(
                prompt=prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Format response like Google PaLM API
            response = {
                "id": f"chatcmpl-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "object": "chat.completion",
                "created": int(datetime.now().timestamp()),
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": content
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {
                    "prompt_tokens": len(prompt) // 4,
                    "completion_tokens": len(content) // 4,
                    "total_tokens": (len(prompt) + len(content)) // 4
                }
            }
            
            self.logger.info(f"Generated response via Gemini4Free: {content[:100]}...")
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error in chat completion: {e}")
            # Return error response
            return {
                "error": str(e),
                "choices": [],
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
            }


# Global adapter instance
adapter = GeminiAPIAdapter()


async def generate_with_gemini4free(
    prompt: str,
    model: str = "gemini-1.5-pro",
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    api_key: Optional[str] = None  # Ignored, for compatibility
) -> str:
    """
    Main function to generate content using Gemini4Free
    Drop-in replacement for real Gemini API calls
    
    Args:
        prompt: Input prompt
        model: Model name
        temperature: Sampling temperature
        max_tokens: Maximum tokens
        api_key: Optional (ignored - no API key needed!)
        
    Returns:
        Generated text
    """
    wrapper = Gemini4FreeWrapper()
    return await wrapper.generate_content(
        prompt=prompt,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens
    )


# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def test_wrapper():
        """Test the Gemini4Free wrapper"""
        wrapper = Gemini4FreeWrapper()
        
        # Check health
        healthy = await wrapper.check_health()
        print(f"Gemini4Free service healthy: {healthy}")
        
        # List models
        models = await wrapper.list_models()
        print(f"Available models: {models}")
        
        # Generate content
        prompt = "Explain the difference between symmetric and asymmetric encryption in cybersecurity."
        response = await wrapper.generate_content(prompt=prompt, model="gemini-1.5-pro")
        print(f"Response: {response}")
    
    asyncio.run(test_wrapper())