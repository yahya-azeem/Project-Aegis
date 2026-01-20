"""
Gemini4Free - Project Aegis Integration
Free Gemini API access for autonomous penetration testing
"""

from .gemini_client import GeminiClient, ChatSession

# Global client storage
gemini_clients: dict = {}

__version__ = "2.0.0"
__all__ = ["GeminiClient", "ChatSession"]