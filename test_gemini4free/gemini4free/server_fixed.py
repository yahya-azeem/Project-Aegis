"""
Gemini4Free - Reverse Proxy Server for Gemini AI
Mimics the official Gemini API interface but provides free access
Enhanced with cookie authentication support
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
from gemini_client_complete import GeminiClient, ChatSession, gemini_clients

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== Pydantic Models ====================

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the message sender")
    content: str = Field(..., description="Content of the message")


class ChatCompletionRequest(BaseModel):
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
    index: int
    message: ChatMessage
    finish_reason: str = "stop"


class ChatCompletionStreamChoice(BaseModel):
    index: int
    delta: Dict[str, Any]
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: Usage


class ChatCompletionStreamResponse(BaseModel):
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: List[ChatCompletionStreamChoice]


class GenerateContentRequest(BaseModel):
    contents: List[Dict[str, Any]]
    generationConfig: Optional[Dict[str, Any]] = None
    safetySettings: Optional[List[Dict[str, Any]]] = None


class CookieAuthRequest(BaseModel):
    secure_1psid: str = Field(..., description="__Secure-1PSID cookie from browser")
    secure_1psidts: Optional[str] = Field(None, description="__Secure-1PSIDTS cookie from browser")


# ==================== Authentication Dependency ====================

async def get_client_from_cookies(
    x_secure_1psid: Optional[str] = Header(None, description="__Secure-1PSID cookie"),
    x_secure_1psidts: Optional[str] = Header(None, description="__Secure-1PSIDTS cookie")
) -> GeminiClient:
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
    if "default" not in gemini_clients:
        client = GeminiClient()
        await client.init()
        gemini_clients["default"] = client
    return gemini_clients["default"]


# ==================== Helper Functions ====================

def count_tokens(text: str) -> int:
    return len(text) // 4


def create_completion_id() -> str:
    return f"chatcmpl-{uuid.uuid4().hex[:8]}"


def get_current_timestamp() -> int:
    return int(datetime.now().timestamp())


def messages_to_prompt(messages: List[ChatMessage]) -> str:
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
    title="Gemini4Free API",
    description="Free reverse proxy for Gemini AI API - Enhanced with cookie authentication",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

chat_sessions: Dict[str, ChatSession] = {}


# ==================== API Endpoints ====================

@app.get("/")
async def root():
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
    try:
        client = GeminiClient(
            secure_1psid=request.secure_1psid,
            secure_1psidts=request.secure_1psidts
        )
        authenticated = await client.init()
        cookie_key = f"{request.secure_1psid}_{request.secure_1psidts}"
        gemini_clients[cookie_key] = client
        mode = "authenticated" if authenticated else "simulation with cookies"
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
    return {
        "authenticated": client.authenticated,
        "session_id": client.session_id,
        "mode": "authenticated" if client.authenticated else "simulation"
    }


@app.get("/v1/models")
async def list_models():
    models = [
        {"id": "gemini-2.5-pro", "object": "model", "created": 1735689600, "owned_by": "google"},
        {"id": "gemini-2.5-flash", "object": "model", "created": 1735689600, "owned_by": "google"},
        {"id": "gemini-2.0-flash", "object": "model", "created": 1735689600, "owned_by": "google"},
        {"id": "gemini-1.5-pro", "object": "model", "created": 1735689600, "owned_by": "google"},
        {"id": "gemini-1.5-flash", "object": "model", "created": 1735689600, "owned_by": "google"}
    ]
    return {"object": "list", "data": models}


@app.post("/v1/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    x_secure_1psid: Optional[str] = Header(None),
    x_secure_1psidts: Optional[str] = Header(None)
):
    try:
        if x_secure_1psid:
            client = await get_client_from_cookies(x_secure_1psid, x_secure_1psidts)
            auth_note = "authenticated" if client.authenticated else "simulation with cookies"
        else:
            client = await get_default_client()
            auth_note = "default (simulation)"
        
        logger.info(f"Using {auth_note} mode for request")
        
        prompt = messages_to_prompt(request.messages)
        completion_id = create_completion_id()
        timestamp = get_current_timestamp()
        input_tokens = count_tokens(prompt)
        
        if request.stream:
            async def generate_stream():
                try:
                    chunk1 = ChatCompletionStreamResponse(
                        id=completion_id,
                        created=timestamp,
                        model=request.model,
                        choices=[ChatCompletionStreamChoice(index=0, delta={"role": "assistant"}, finish_reason=None)]
                    )
                    yield f"data: {chunk1.model_dump_json()}\n\n"
                    
                    response_text = ""
                    chunk_count = 0
                    
                    async for chunk in client.generate_content(
                        prompt=prompt,
                        model=request.model,
                        stream=True,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens
                    ):
                        response_text += chunk
                        chunk_count += 1
                        
                        chunk_data = ChatCompletionStreamResponse(
                            id=completion_id,
                            created=timestamp,
                            model=request.model,
                            choices=[ChatCompletionStreamChoice(index=0, delta={"content": chunk}, finish_reason=None)]
                        )
                        yield f"data: {chunk_data.model_dump_json()}\n\n"
                        
                        if chunk_count % 3 == 0:
                            await asyncio.sleep(0.01)
                    
                    chunk_final = ChatCompletionStreamResponse(
                        id=completion_id,
                        created=timestamp,
                        model=request.model,
                        choices=[ChatCompletionStreamChoice(index=0, delta={}, finish_reason="stop")]
                    )
                    yield f"data: {chunk_final.model_dump_json()}\n\n"
                    yield "data: [DONE]\n\n"
                    
                except Exception as e:
                    error_chunk = {"id": completion_id, "object": "chat.completion.chunk", "created": timestamp, "model": request.model, "choices": [], "error": str(e)}
                    yield f"data: {json.dumps(error_chunk)}\n\n"
                    yield "data: [DONE]\n\n"
            
            return StreamingResponse(generate_stream(), media_type="text/plain")
        
        else:
            response_text = await client.generate_content(
                prompt=prompt,
                model=request.model,
                stream=False,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            output_tokens = count_tokens(response_text)
            total_tokens = input_tokens + output_tokens
            
            response = ChatCompletionResponse(
                id=completion_id,
                created=timestamp,
                model=request.model,
                choices=[ChatCompletionChoice(index=0, message=ChatMessage(role="assistant", content=response_text), finish_reason="stop")],
                usage=Usage(prompt_tokens=input_tokens, completion_tokens=output_tokens, total_tokens=total_tokens)
            )
            
            return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "gemini4free",
        "timestamp": get_current_timestamp(),
        "version": "2.0.0",
        "features": ["authentication", "streaming", "multiple_models"]
    }


@app.on_event("startup")
async def startup_event():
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
    for client in gemini_clients.values():
        await client.client.aclose()
    gemini_clients.clear()
    print("\n🛑 Gemini4Free API Server Shut Down!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server_fixed:app", host="0.0.0.0", port=8000, reload=True, log_level="info")