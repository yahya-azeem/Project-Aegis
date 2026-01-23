
Gemini Client - Reverse engineered client for Google Gemini web interface
Integrated with Project Aegis for API-free Gemini access


import asyncio
import json
import re
import uuid
from typing import AsyncGenerator, Dict, List, Optional, Any, Union
import httpx
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import browser_cookie3
import time
import random
import logging
from urllib.parse import urlencode

logger = logging.getLogger(__name__)


class GeminiAuthError(Exception):
    """Raised when authentication fails"""
    pass


class GeminiClient:
    """Client for interacting with Gemini web interface"""
    
    def __init__(self, secure_1psid: Optional[str] = None, secure_1psidts: Optional[str] = None):
        """
        Initialize Gemini client
        """
        self.authenticated = False
        
    async def init(self) -> bool:
        return False
    
    async def generate_content(self, prompt: str, model: str, stream: bool, temperature: float, max_tokens: Optional[int]) -> Union[str, AsyncGenerator[str, None]]:
        """Generate content using Gemini"""
        if stream:
            return self._generate_content_stream_simulated(prompt, model, temperature, max_tokens)
        else:
            return await self._generate_content_simulated(prompt, model, temperature, max_tokens)

    async def _generate_content_simulated(self, prompt: str, model: str, temperature: float, max_tokens: Optional[int]) -> str:
        """Generate content using simulation mode"""
        full_response = ""
        async for chunk in self._generate_content_stream_simulated(prompt, model, temperature, max_tokens):
            full_response += chunk
        return full_response

    async def _generate_content_stream_simulated(self, prompt: str, model: str, temperature: float, max_tokens: Optional[int]) -> AsyncGenerator[str, None]:
        """Simulated streaming response"""
        auth_status = "authenticated" if self.authenticated else "anonymous"
        sentences = [
            f"[{auth_status} mode] I'll help you with that request.",
            f"You asked: {prompt[:50]}...",
            "This is a response from the Gemini reverse proxy.",
        ]
        for sentence in sentences:
            await asyncio.sleep(0.05)
            yield sentence + " "


class ChatSession:
    """Chat session for multi-turn conversations"""
    
    def __init__(self, client: GeminiClient, model: str = "gemini-2.5-pro"):
        self.client = client
        self.model = model
        self.history: List[Dict[str, str]] = []
        self.session_id = str(uuid.uuid4())
    
    async def send_message(self, message: str, stream: bool = False) -> Union[str, AsyncGenerator[str, None]]:
        """Send a message in the chat session"""
        context = ""
        for turn in self.history:
            context += f"User: {turn['user']}\nAssistant: {turn['assistant']}\n\n"
        
        full_prompt = context + f"User: {message}\nAssistant: "
        
        if stream:
            response_generator = self.client.generate_content(full_prompt, self.model, stream=True, temperature=0.7, max_tokens=None)
            
            async def streaming_response():
                assistant_response = ""
                async for chunk in response_generator:
                    assistant_response += chunk
                    yield chunk
                
                self.history.append({"user": message, "assistant": assistant_response})
            
            return streaming_response()
        else:
            response = await self.client.generate_content(full_prompt, self.model, stream=False, temperature=0.7, max_tokens=None)
            self.history.append({"user": message, "assistant": response})
            return response
