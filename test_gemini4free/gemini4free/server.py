"""
Gemini4Free - Reverse Proxy Server for Gemini AI
Mimics the official Gemini API interface but provides free access
Enhanced with cookie-based authentication support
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
from gemini_client import GeminiClient, ChatSession, gemini_clients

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
    x_secure_1psid: Optional[str] = Header(None, description="__Secure-1PSID cookie"),
    x_secure_1psidts: Optional[str] = Header(None, description="__Secure-1PSIDTS cookie")
) -> GeminiClient:
    """
    Get or create a GeminiClient based on provided cookies
    """
    # Create a unique key for this cookie combination
    cookie_key = f"{x_secure_1psid}_{x_secure_1psidts}"
    
    if cookie_key not in gemini_clients:
        # Create new client with provided cookies
        client = GeminiClient(
            secure_1psid=x_secure_1psid,
            secure_1psidts=x_secure_1psidts
        )
        
        # Initialize the client
        await client.init()
        
        # Store it
        gemini_clients[cookie_key] = client
        
        auth_status = "authenticated" if client.authenticated else "simulation"
        logger.info(f"Created new client ({auth_status} mode)")
    
    return gemini_clients[cookie_key]


async def get_default_client() -> GeminiClient:
    """Get the default client (no authentication)"""
    if "default" not in gemini_clients:
        client = GeminiClient()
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
    
    # Add the assistant prefix for the response
    prompt_parts.append("Assistant:")
    
    return "\n\n".join(prompt_parts)


# ==================== FastAPI App ====================

app = FastAPI(
    title="Gemini4Free API",
    description="Free reverse proxy for Gemini AI API - Enhanced with cookie authentication",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Store active chat sessions
chat_sessions: Dict[str, ChatSession] = {}


# ==================== API Endpoints ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Gemini4Free API - Enhanced with cookie authentication",
        "version": "2.0.0",
        "features": {
            "authentication": "Cookie-based (optional)",
            "modes": ["simulation", "authenticated"],
            "endpoints": {
                "chat_completions": "/v1/chat/completions",
                "set_cookies": "/v1/auth/cookies",
                "models": "/v1/models",
                "docs": "/docs"
            }
        }
    }


@app.post("/v1/auth/cookies")
async def set_auth_cookies(request: CookieAuthRequest):
    """
    Set authentication cookies for your session
    This allows you to use your own Google account's Gemini features
    """
    try:
        # Create a new client with the provided cookies
        client = GeminiClient(
            secure_1psid=request.secure_1psid,
            secure_1psidts=request.secure_1psidts
        )
        
        # Initialize the client
        authenticated = await client.init()
        
        # Store the client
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
async def get_auth_status(
    client: GeminiClient = Depends(get_default_client)
):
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
        {
            "id": "gemini-2.5-pro",
            "object": "model",
            "created": 1735689600,
            "owned_by": "google",
            "permission": []
        },
        {
            "id": "gemini-2.5-flash",
            "object": "model",
            "created": 1735689600,
            "owned_by": "google",
            "permission": []
        },
        {
            "id": "gemini-2.0-flash",
            "object": "model",
            "created": 1735689600,
            "owned_by": "google",
            "permission": []
        },
        {
            "id": "gemini-1.5-pro",
            "object": "model",
            "created": 1735689600,
            "owned_by": "google",
            "permission": []
        },
        {
            "id": "gemini-1.5-flash",
            "object": "model",
            "created": 1735689600,
            "owned_by": "google",
            "permission": []
        }
    ]
    
    return {
        "object": "list",
        "data": models
    }


@app.post("/v1/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    x_secure_1psid: Optional[str] = Header(None, description="__Secure-1PSID cookie"),
    x_secure_1psidts: Optional[str] = Header(None, description="__Secure-1PSIDTS cookie")
):
    """OpenAI-compatible chat completions endpoint with optional authentication"""
    
    try:
        # Get the appropriate client based on cookies
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
            auth_note = "authenticated" if client.authenticated else "simulation with cookies"
        else:
            client = await get_default_client()
            auth_note = "default (simulation)"
        
        logger.info(f"Using {auth_note} mode for request")
        
        # Convert messages to prompt
        prompt = messages_to_prompt(request.messages)
        
        # Create a unique ID for this completion
        completion_id = create_completion_id()
        timestamp = get_current_timestamp()
        
        # Calculate input tokens
        input_tokens = count_tokens(prompt)
        
        if request.stream:
            # Streaming response
            async def generate_stream():
                try:
                    # First chunk - role
                    chunk1 = ChatCompletionStreamResponse(
                        id=completion_id,
                        created=timestamp,
                        model=request.model,
                        choices=[
                            ChatCompletionStreamChoice(
                                index=0,
                                delta={"role": "assistant"},
                                finish_reason=None
                            )
                        ]
                    )
                    yield f"data: {chunk1.model_dump_json()}\n\n"
                    
                    # Generate response chunks
                    response_text = ""
                    chunk_count = 0
                    
                    # Use the appropriate client
                    async for chunk in client.generate_content(
                        prompt=prompt,
                        model=request.model,
                        stream=True,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens
                    ):
                        response_text += chunk
                        chunk_count += 1
                        
                        # Send chunk
                        chunk_data = ChatCompletionStreamResponse(
                            id=completion_id,
                            created=timestamp,
                            model=request.model,
                            choices=[
                                ChatCompletionStreamChoice(
                                    index=0,
                                    delta={"content": chunk},
                                    finish_reason=None
                                )
                            ]
                        )
                        yield f"data: {chunk_data.model_dump_json()}\n\n"
                        
                        # Add small delay to prevent overwhelming the client
                        if chunk_count % 3 == 0:
                            await asyncio.sleep(0.01)
                    
                    # Final chunk
                    chunk_final = ChatCompletionStreamResponse(
                        id=completion_id,
                        created=timestamp,
                        model=request.model,
                        choices=[
                            ChatCompletionStreamChoice(
                                index=0,
                                delta={},
                                finish_reason="stop"
                            )
                        ]
                    )
                    yield f"data: {chunk_final.model_dump_json()}\n\n"
                    yield "data: [DONE]\n\n"
                    
                except Exception as e:
                    # Send error chunk
                    error_chunk = {
                        "id": completion_id,
                        "object": "chat.completion.chunk",
                        "created": timestamp,
                        "model": request.model,
                        "choices": [],
                        "error": str(e)
                    }
                    yield f"data: {json.dumps(error_chunk)}\n\n"
                    yield "data: [DONE]\n\n"
            
            return StreamingResponse(
                generate_stream(), 
                media_type="text/plain",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no"
                }
            )
        
        else:
            # Non-streaming response
            response_text = await client.generate_content(
                prompt=prompt,
                model=request.model,
                stream=False,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            # Calculate output tokens
            output_tokens = count_tokens(response_text)
            total_tokens = input_tokens + output_tokens
            
            response = ChatCompletionResponse(
                id=completion_id,
                created=timestamp,
                model=request.model,
                choices=[
                    ChatCompletionChoice(
                        index=0,
                        message=ChatMessage(role="assistant", content=response_text),
                        finish_reason="stop"
                    )
                ],
                usage=Usage(
                    prompt_tokens=input_tokens,
                    completion_tokens=output_tokens,
                    total_tokens=total_tokens
                )
            )
            
            return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1beta/models/{model}:generateContent")
async def generate_content(
    model: str, 
    request: GenerateContentRequest,
    x_secure_1psid: Optional[str] = Header(None, description="__Secure-1PSID cookie"),
    x_secure_1psidts: Optional[str] = Header(None, description="__Secure-1PSIDTS cookie")
):
    """Native Gemini API format - Generate content with optional authentication"""
    
    try:
        # Get the appropriate client based on cookies
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
        else:
            client = await get_default_client()
        
        # Extract prompt from Gemini native format
        prompt_parts = []
        for content in request.contents:
            if "parts" in content:
                for part in content["parts"]:
                    if "text" in part:
                        prompt_parts.append(part["text"])
        
        prompt = "\n\n".join(prompt_parts)
        
        # Get generation config
        generation_config = request.generationConfig or {}
        temperature = generation_config.get("temperature", 0.7)
        max_tokens = generation_config.get("maxOutputTokens")
        
        # Generate content
        response_text = await client.generate_content(
            prompt=prompt,
            model=model,
            stream=False,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # Format response in Gemini native format
        return {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": response_text}
                        ],
                        "role": "model"
                    },
                    "finishReason": "STOP",
                    "index": 0,
                    "safetyRatings": [
                        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "probability": "NEGLIGIBLE"},
                        {"category": "HARM_CATEGORY_HATE_SPEECH", "probability": "NEGLIGIBLE"},
                        {"category": "HARM_CATEGORY_HARASSMENT", "probability": "NEGLIGIBLE"},
                        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "probability": "NEGLIGIBLE"}
                    ]
                }
            ],
            "usageMetadata": {
                "promptTokenCount": count_tokens(prompt),
                "candidatesTokenCount": count_tokens(response_text),
                "totalTokenCount": count_tokens(prompt) + count_tokens(response_text)
            },
            "modelVersion": model
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1beta/models/{model}:streamGenerateContent")
async def stream_generate_content(
    model: str, 
    request: GenerateContentRequest,
    x_secure_1psid: Optional[str] = Header(None, description="__Secure-1PSID cookie"),
    x_secure_1psidts: Optional[str] = Header(None, description="__Secure-1PSIDTS cookie")
):
    """Native Gemini API format - Stream generate content with optional authentication"""
    
    try:
        # Get the appropriate client based on cookies
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
        else:
            client = await get_default_client()
        
        # Extract prompt
        prompt_parts = []
        for content in request.contents:
            if "parts" in content:
                for part in content["parts"]:
                    if "text" in part:
                        prompt_parts.append(part["text"])
        
        prompt = "\n\n".join(prompt_parts)
        
        # Get generation config
        generation_config = request.generationConfig or {}
        temperature = generation_config.get("temperature", 0.7)
        max_tokens = generation_config.get("maxOutputTokens")
        
        async def generate_stream():
            async for chunk in client.generate_content(
                prompt=prompt,
                model=model,
                stream=True,
                temperature=temperature,
                max_tokens=max_tokens
            ):
                chunk_data = {
                    "candidates": [
                        {
                            "content": {
                                "parts": [
                                    {"text": chunk}
                                ],
                                "role": "model"
                            },
                            "finishReason": "STOP",
                            "index": 0
                        }
                    ]
                }
                yield f"data: {json.dumps(chunk_data)}\n\n"
            
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(generate_stream(), media_type="text/plain")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "gemini4free",
        "timestamp": get_current_timestamp(),
        "version": "2.0.0",
        "features": ["authentication", "streaming", "multiple_models"]
    }


# ==================== Startup and Shutdown ====================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("🚀 Gemini4Free API Server Started!")
    print("📡 Endpoints available:")
    print("   - Chat Completions: POST /v1/chat/completions")
    print("   - Set Cookies: POST /v1/auth/cookies")
    print("   - Auth Status: GET /v1/auth/status")
    print("   - List Models: GET /v1/models")
    print("   - Health Check: GET /health")
    print("   - Documentation: GET /docs")
    print("\n🔑 Authentication:")
    print("   - No cookies = Simulation mode")
    print("   - With cookies = Attempts real Gemini API access")
    print("\n📖 To use your account:")
    print("   1. Get cookies from gemini.google.com")
    print("   2. POST to /v1/auth/cookies")
    print("   3. Include cookies in headers for requests")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    # Close all client connections
    for client in gemini_clients.values():
        await client.client.aclose()
    gemini_clients.clear()
    print("\n🛑 Gemini4Free API Server Shut Down!")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )