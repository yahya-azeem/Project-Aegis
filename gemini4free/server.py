"""
Gemini4Free - Reverse Proxy Server for Gemini AI
Integrated with Project Aegis for API-free Gemini access
"""

import json
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from fastapi import FastAPI, HTTPException, Request, Response, Header, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import asyncio
import time
import random
import logging
from gemini_client import GeminiClient, ChatSession
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== Pydantic Models ====================

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str = Field(..., description="Role of the message sender (user, assistant, system)")
    content: str = Field(..., description="Content of the message")


class ChatCompletionRequest(BaseModel):
    """Request model for chat completions"""
    model: str = Field(..., description="Model to use for completion")
    messages: List[ChatMessage] = Field(..., description="List of messages")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, ge=1, description="Maximum tokens to generate")
    stream: Optional[bool] = Field(False, description="Whether to stream the response")
    top_p: Optional[float] = Field(1.0, ge=0.0, le=1.0, description="Top-p sampling parameter")
    n: Optional[int] = Field(1, ge=1, le=10, description="Number of completions to generate")
    stop: Optional[List[str]] = Field(None, description="Stop sequences")
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0, description="Presence penalty")
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    seed: Optional[int] = Field(None, description="Random seed")


class ChatCompletionChoice(BaseModel):
    """Chat completion choice"""
    index: int
    message: ChatMessage
    finish_reason: str = "stop"


class ChatCompletionStreamChoice(BaseModel):
    """Chat completion choice for streaming"""
    index: int
    delta: Dict[str, Any]
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    """Token usage information"""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    """Response model for chat completions"""
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: Usage


class ChatCompletionStreamResponse(BaseModel):
    """Stream response model for chat completions"""
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: List[ChatCompletionStreamChoice]


class GenerateContentRequest(BaseModel):
    """Request model for direct content generation (Gemini native format)"""
    contents: List[Dict[str, Any]]
    generationConfig: Optional[Dict[str, Any]] = None
    safetySettings: Optional[List[Dict[str, Any]]] = None


class GenerateContentResponse(BaseModel):
    """Response model for direct content generation"""
    candidates: List[Dict[str, Any]]
    usageMetadata: Dict[str, int]
    modelVersion: str


class CookieAuthRequest(BaseModel):
    """Request model for setting authentication cookies"""
    secure_1psid: str = Field(..., description="__Secure-1PSID cookie from browser")
    secure_1psidts: Optional[str] = Field(None, description="__Secure-1PSIDTS cookie from browser")


# ==================== Authentication Dependency ====================

async def get_client_from_cookies(
    x_secure_1psid: Optional[str] = Header(None),
    x_secure_1psidts: Optional[str] = Header(None)
) -> GeminiClient:
    """
    Get or create a GeminiClient based on provided cookies
    """
    cookie_key = f"{x_secure_1psid}_{x_secure_1psidts}"
    
    if cookie_key not in gemini_clients:
        client = GeminiClient(
            secure_1psid=x_secure_1psid,
            secure_1psidts=x_secure_1psidts
        )
        await client.init()
        gemini_clients[cookie_key] = client
        
        auth_status = "authenticated" if client.authenticated else "simulation"
        logger.info(f"Created new client ({auth_status} mode)")
    
    return gemini_clients[cookie_key]


async def get_default_client() -> GeminiClient:
    """Get the default client, authenticated if cookies are available."""
    if "default" not in gemini_clients:
        secure_1psid = os.environ.get("SECURE_1PSID")
        secure_1psidts = os.environ.get("SECURE_1PSIDTS")
        
        client = GeminiClient(
            secure_1psid=secure_1psid,
            secure_1psidts=secure_1psidts
        )
        await client.init()
        gemini_clients["default"] = client
    
    return gemini_clients["default"]

# ==================== Helper Functions ====================

def count_tokens(text: str) -> int:
    """Rough token estimation"""
    return len(text) // 4


def create_completion_id() -> str:
    """Create a completion ID"""
    return f"chatcmpl-{uuid.uuid4().hex[:8]}"


def get_current_timestamp() -> int:
    """Get current Unix timestamp"""
    return int(datetime.now().timestamp())


def messages_to_prompt(messages: List[ChatMessage]) -> str:
    """Convert messages list to a single prompt"""
    prompt_parts = []
    
    for message in messages:
        if message.role == "system":
            prompt_parts.append(f"System: {message.content}")
        elif message.role == "user":
            prompt_parts.append(f"User: {message.content}")
        elif message.role == "assistant":
            prompt_parts.append(f"Assistant: {message.content}")
    
    prompt_parts.append("Assistant:")
    
    return "\n\n".join(prompt_parts)


# ==================== FastAPI App ====================

app = FastAPI(
    title="Gemini4Free API - Project Aegis Integration",
    description="Free reverse proxy for Gemini AI API - No API key required",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

chat_sessions: Dict[str, ChatSession] = {}
gemini_clients: Dict[str, GeminiClient] = {}


# ==================== API Endpoints ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Gemini4Free API - Project Aegis Integration",
        "version": "2.0.0",
        "features": {
            "authentication": "Cookie-based (optional)",
            "modes": ["simulation", "authenticated"],
            "endpoints": {
                "chat_completions": "/v1/chat/completions",
                "set_cookies": "/v1/auth/cookies",
                "models": "/v1/models",
                "docs": "/docs"
            },
            "note": "No API key required! Works out of the box."
        }
    }


@app.post("/v1/auth/cookies")
async def set_auth_cookies(request: CookieAuthRequest):
    """
    Set authentication cookies for your session
    """
    try:
        client = GeminiClient(
            secure_1psid=request.secure_1psid,
            secure_1psidts=request.secure_1psidts
        )
        authenticated = await client.init()
        cookie_key = f"{request.secure_1psid}_{request.secure_1psidts}"
        gemini_clients[cookie_key] = client
        mode = "authenticated" if authenticated else "simulation"
        
        return {
            "status": "success",
            "message": f"Authentication cookies set. Running in {mode} mode.",
            "authenticated": authenticated,
            "session_id": client.session_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/v1/auth/status")
async def get_auth_status(client: GeminiClient = Depends(get_default_client)):
    """Check authentication status"""
    return {
        "authenticated": client.authenticated,
        "session_id": client.session_id,
        "mode": "authenticated" if client.authenticated else "simulation"
    }


@app.get("/v1/models")
async def list_models():
    """List available models"""
    models = [
        {"id": "gemini-2.5-pro", "object": "model", "created": 1735689600, "owned_by": "google", "permission": []},
        {"id": "gemini-2.5-flash", "object": "model", "created": 1735689600, "owned_by": "google", "permission": []},
        {"id": "gemini-2.0-flash", "object": "model", "created": 1735689600, "owned_by": "google", "permission": []},
        {"id": "gemini-1.5-pro", "object": "model", "created": 1735689600, "owned_by": "google", "permission": []},
        {"id": "gemini-1.5-flash", "object": "model", "created": 1735689600, "owned_by": "google", "permission": []}
    ]
    return {"object": "list", "data": models}


@app.post("/v1/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    x_secure_1psid: Optional[str] = Header(None),
    x_secure_1psidts: Optional[str] = Header(None)
):
    """OpenAI-compatible chat completions endpoint"""
    try:
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
        else:
            client = await get_default_client()
        
        prompt = messages_to_prompt(request.messages)
        
        if request.stream:
            return StreamingResponse(
                client.generate_content(prompt, request.model, True, request.temperature, request.max_tokens),
                media_type="text/event-stream"
            )
        else:
            response_text = client.generate_content(
                prompt, request.model, False, request.temperature, request.max_tokens
            )
            
            if asyncio.iscoroutine(response_text):
                response_text = await response_text

            return ChatCompletionResponse(
                id=create_completion_id(),
                created=get_current_timestamp(),
                model=request.model,
                choices=[ChatCompletionChoice(index=0, message=ChatMessage(role="assistant", content=response_text), finish_reason="stop")],
                usage=Usage(prompt_tokens=count_tokens(prompt), completion_tokens=count_tokens(response_text), total_tokens=count_tokens(prompt) + count_tokens(response_text))
            )
    except Exception as e:
        logger.error(f"Error in chat_completions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1beta/models/{model}:generateContent")
async def generate_content(
    model: str, 
    request: GenerateContentRequest,
    x_secure_1psid: Optional[str] = Header(None),
    x_secure_1psidts: Optional[str] = Header(None)
):
    """Native Gemini API format"""
    try:
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
        else:
            client = await get_default_client()
            
        prompt = "\n\n".join([part["text"] for content in request.contents for part in content["parts"] if "text" in part])
        
        response_text = await client.generate_content(
            prompt, model, False, request.generationConfig.get("temperature", 0.7) if request.generationConfig else 0.7,
            request.generationConfig.get("maxOutputTokens") if request.generationConfig else None
        )
        if asyncio.iscoroutine(response_text):
            response_text = await response_text

        return {
            "candidates": [{"content": {"parts": [{"text": response_text}], "role": "model"}, "finishReason": "STOP", "index": 0, "safetyRatings": []}],
            "usageMetadata": {"promptTokenCount": count_tokens(prompt), "candidatesTokenCount": count_tokens(response_text), "totalTokenCount": count_tokens(prompt) + count_tokens(response_text)},
            "modelVersion": model
        }
    except Exception as e:
        logger.error(f"Error in generate_content: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1beta/models/{model}:streamGenerateContent")
async def stream_generate_content(
    model: str, 
    request: GenerateContentRequest,
    x_secure_1psid: Optional[str] = Header(None),
    x_secure_1psidts: Optional[str] = Header(None)
):
    """Native Gemini API format - streaming"""
    try:
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
        else:
            client = await get_default_client()
            
        prompt = "\n\n".join([part["text"] for content in request.contents for part in content["parts"] if "text" in part])
        
        async def generate_stream():
            async for chunk in client.generate_content(
                prompt, model, True, request.generationConfig.get("temperature", 0.7) if request.generationConfig else 0.7,
                request.generationConfig.get("maxOutputTokens") if request.generationConfig else None
            ):
                yield f"data: {json.dumps({'candidates': [{'content': {'parts': [{'text': chunk}], 'role': 'model'}}]})}\n\n"
        
        return StreamingResponse(generate_stream(), media_type="text/event-stream")
    except Exception as e:
        logger.error(f"Error in stream_generate_content: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "gemini4free", "timestamp": get_current_timestamp(), "version": "2.0.0"}


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("🚀 Gemini4Free API Server Started!")
    await get_default_client()
    print("📡 Endpoints available:")
    print("   - Chat Completions: POST /v1/chat/completions")
    print("   - Health Check: GET /health")
    print("   - Documentation: GET /docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    for client in gemini_clients.values():
        if client.client:
            await client.client.aclose()
    gemini_clients.clear()
    print("\n🛑 Gemini4Free API Server Shut Down!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True, log_level="info")