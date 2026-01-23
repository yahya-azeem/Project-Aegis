"""
Example usage of Gemini4Free API - Enhanced with cookie authentication
Demonstrates how to use the reverse proxy with and without authentication
"""

import asyncio
import json
from typing import AsyncGenerator
import httpx


class Gemini4FreeClient:
    """Simple client for Gemini4Free API with authentication support"""
    
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = "free"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=120.0)
        self.cookies = {}
        
    def set_cookies(self, secure_1psid: str, secure_1psidts: str = None):
        """Set authentication cookies"""
        self.cookies = {
            "secure_1psid": secure_1psid,
            "secure_1psidts": secure_1psidts
        }
        
    def get_headers(self):
        """Get headers with optional cookies"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Add cookies as headers if available
        if self.cookies.get("secure_1psid"):
            headers["X-Secure-1PSID"] = self.cookies["secure_1psid"]
        if self.cookies.get("secure_1psidts"):
            headers["X-Secure-1PSIDTS"] = self.cookies["secure_1psidts"]
            
        return headers
    
    async def set_auth_cookies(self, secure_1psid: str, secure_1psidts: str = None):
        """Set authentication cookies via API"""
        response = await self.client.post(
            f"{self.base_url}/v1/auth/cookies",
            json={
                "secure_1psid": secure_1psid,
                "secure_1psidts": secure_1psidts
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            self.set_cookies(secure_1psid, secure_1psidts)
            return data
        else:
            raise Exception(f"Failed to set cookies: {response.text}")
    
    async def get_auth_status(self):
        """Check authentication status"""
        response = await self.client.get(
            f"{self.base_url}/v1/auth/status",
            headers=self.get_headers()
        )
        return response.json()
    
    async def chat_completions(self, **kwargs):
        """Make chat completion request"""
        response = await self.client.post(
            f"{self.base_url}/v1/chat/completions",
            headers=self.get_headers(),
            json=kwargs
        )
        return response.json()
    
    async def stream_chat_completions(self, **kwargs):
        """Stream chat completion request"""
        async with self.client.stream(
            "POST",
            f"{self.base_url}/v1/chat/completions",
            headers=self.get_headers(),
            json=kwargs
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data_str = line[6:]  # Remove "data: " prefix
                    if data_str != "[DONE]":
                        try:
                            yield json.loads(data_str)
                        except json.JSONDecodeError:
                            pass
    
    async def list_models(self):
        """List available models"""
        response = await self.client.get(
            f"{self.base_url}/v1/models",
            headers=self.get_headers()
        )
        return response.json()
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


async def example_1_no_auth():
    """Example 1: Using without authentication (simulation mode)"""
    print("=== Example 1: No Authentication (Simulation Mode) ===")
    
    client = Gemini4FreeClient()
    
    # Check auth status
    auth_status = await client.get_auth_status()
    print(f"Auth Status: {auth_status}")
    
    response = await client.chat_completions(
        model="gemini-2.5-pro",
        messages=[
            {"role": "user", "content": "What is artificial intelligence?"}
        ],
        temperature=0.7,
        max_tokens=200
    )
    
    print("Response:")
    print(response["choices"][0]["message"]["content"])
    print(f"\nUsage: {response['usage']}")
    
    await client.close()


async def example_2_with_cookie_auth():
    """Example 2: Using with cookie authentication"""
    print("\n=== Example 2: Cookie Authentication ===")
    
    client = Gemini4FreeClient()
    
    # IMPORTANT: Replace these with your actual cookies!
    # Here's how to get them:
    # 1. Go to https://gemini.google.com and log in
    # 2. Open browser dev tools (F12)
    # 3. Go to Application tab → Cookies
    # 4. Find __Secure-1PSID and __Secure-1PSIDTS cookies
    # 5. Copy their values
    
    print("📖 To use your own Google account:")
    print("1. Go to https://gemini.google.com and log in")
    print("2. Open browser dev tools (F12)")
    print("3. Go to Application tab → Cookies")
    print("4. Find __Secure-1PSID cookie and copy its value")
    print("5. Use that value below:")
    print()
    print("# Example (replace with your actual cookie):")
    print("# await client.set_auth_cookies('your_secure_1psid_here')")
    print()
    
    # Simulate setting cookies (this would be real in practice)
    # await client.set_auth_cookies('your_actual_cookie_here')
    
    # For demo, we'll just show the auth status
    auth_status = await client.get_auth_status()
    print(f"Current Auth Status: {json.dumps(auth_status, indent=2)}")
    
    await client.close()


async def example_3_multi_turn_with_auth():
    """Example 3: Multi-turn conversation with authentication headers"""
    print("\n=== Example 3: Multi-turn Conversation (with auth headers) ===")
    
    client = Gemini4FreeClient()
    
    # Example of setting cookies manually
    # client.set_cookies('your_secure_1psid', 'your_secure_1psidts')
    
    messages = [
        {"role": "system", "content": "You are a helpful assistant specialized in programming."},
        {"role": "user", "content": "What is Python?"},
    ]
    
    # First turn
    print("User: What is Python?")
    response1 = await client.chat_completions(
        model="gemini-2.5-pro",
        messages=messages,
        temperature=0.5
    )
    
    assistant_response1 = response1["choices"][0]["message"]["content"]
    print(f"Assistant: {assistant_response1[:100]}...")
    
    # Add assistant response to history
    messages.append({"role": "assistant", "content": assistant_response1})
    
    # Second turn
    messages.append({"role": "user", "content": "Can you give me a simple example?"})
    print("\nUser: Can you give me a simple example?")
    
    response2 = await client.chat_completions(
        model="gemini-2.5-pro",
        messages=messages,
        temperature=0.5
    )
    
    assistant_response2 = response2["choices"][0]["message"]["content"]
    print(f"Assistant: {assistant_response2[:100]}...")
    
    await client.close()


async def example_4_streaming_with_auth():
    """Example 4: Streaming with authentication"""
    print("\n=== Example 4: Streaming Response ===")
    
    client = Gemini4FreeClient()
    
    # Set cookies if you have them
    # client.set_cookies('your_secure_1psid', 'your_secure_1psidts')
    
    print("Streaming response:")
    
    try:
        stream = client.stream_chat_completions(
            model="gemini-2.5-pro",
            messages=[
                {"role": "user", "content": "Write a haiku about AI"}
            ],
            temperature=0.8,
            stream=True
        )
        
        chunk_count = 0
        async for chunk in stream:
            if "choices" in chunk and len(chunk["choices"]) > 0:
                delta = chunk["choices"][0].get("delta", {})
                if "content" in delta:
                    content = delta["content"]
                    print(content, end="", flush=True)
                    chunk_count += 1
        
        print(f"\n\n[Streaming complete - {chunk_count} chunks received]")
        
    except Exception as e:
        print(f"\n[Streaming error: {e}]")
        print("Note: Streaming may not work with all HTTP clients")
    
    await client.close()


async def example_5_different_models():
    """Example 5: Try different models"""
    print("\n=== Example 5: Available Models ===")
    
    client = Gemini4FreeClient()
    
    models_response = await client.list_models()
    
    print("Available models:")
    for model in models_response["data"]:
        print(f"  - {model['id']} (by {model['owned_by']})")
    
    # Try different models
    for model_name in ["gemini-2.5-flash", "gemini-1.5-pro"]:
        print(f"\n--- Testing {model_name} ---")
        
        response = await client.chat_completions(
            model=model_name,
            messages=[
                {"role": "user", "content": f"What model are you? Reply with version only."}
            ],
            temperature=0.1
        )
        
        print(f"Response: {response['choices'][0]['message']['content'][:50]}")
    
    await client.close()


async def example_6_native_gemini_format():
    """Example 6: Using native Gemini API format"""
    print("\n=== Example 6: Native Gemini API Format ===")
    
    # Direct HTTP request using Gemini's native format
    async with httpx.AsyncClient() as client:
        request_data = {
            "contents": [
                {
                    "parts": [
                        {"text": "Explain the theory of relativity"}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 200
            }
        }
        
        # Add auth cookies as headers if available
        headers = {"Content-Type": "application/json"}
        # headers["X-Secure-1PSID"] = "your_cookie_here"  # Uncomment and add your cookie
        
        response = await client.post(
            "http://localhost:8000/v1beta/models/gemini-2.5-pro:generateContent",
            json=request_data,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            
            if "candidates" in result and len(result["candidates"]) > 0:
                content = result["candidates"][0]["content"]["parts"][0]["text"]
                print("Response:")
                print(content)
                
                print(f"\nUsage: {result['usageMetadata']}")
        else:
            print(f"Error: {response.status_code} - {response.text}")


async def example_7_how_to_get_cookies():
    """Example 7: Detailed guide on how to get cookies"""
    print("\n" + "="*60)
    print("📖 HOW TO GET YOUR GOOGLE GEMINI COOKIES")
    print("="*60)
    
    print("""
Step-by-step guide to extract your authentication cookies:

1. 🔐 LOG IN TO GEMINI
   - Go to https://gemini.google.com
   - Sign in with your Google account
   - Make sure you have access to Gemini Pro features

2. 🛠️ OPEN DEVELOPER TOOLS
   - Press F12 (or right-click → Inspect)
   - Go to the "Application" tab (Chrome/Edge) or "Storage" tab (Firefox)

3. 🍪 FIND COOKIES
   - In the left sidebar, expand "Cookies"
   - Click on "https://gemini.google.com"
   - Look for these specific cookies:
     
     • __Secure-1PSID (required)
       - This is the main authentication cookie
       - Usually starts with something like "g.a000gai..."
       - Copy the entire value
     
     • __Secure-1PSIDTS (optional but recommended)
       - This is a secondary session cookie
       - Provides additional security
       - Copy the entire value if present

4. 💾 SAVE THE COOKIES
   - Copy both cookie values
   - Store them securely (treat like passwords!)
   - You'll use these in your API requests

5. 🧪 TEST THE COOKIES
   
   Option A: Using the /v1/auth/cookies endpoint
   ```python
   client = Gemini4FreeClient()
   await client.set_auth_cookies(
       secure_1psid="your_cookie_here",
       secure_1psidts="your_optional_cookie_here"
   )
   ```
   
   Option B: Using headers directly
   ```python
   headers = {
       "X-Secure-1PSID": "your_cookie_here",
       "X-Secure-1PSIDTS": "your_optional_cookie_here"
   }
   ```

6. ✅ VERIFY AUTHENTICATION
   - Check /v1/auth/status endpoint
   - If "authenticated": true, you're using your real account!
   - If "authenticated": false, check your cookies

⚠️ SECURITY WARNINGS:
   - Never share your cookies with anyone
   - Never commit cookies to git repositories
   - Cookies can expire - you may need to refresh them
   - Use environment variables for production deployments

🎯 BENEFITS OF USING YOUR COOKIES:
   ✓ Access to Gemini Pro features you paid for
   ✓ Higher rate limits
   ✓ Better response quality
   ✓ Access to latest models
   ✓ Your conversation history (if enabled)

🔍 TROUBLESHOOTING:
   - If authentication fails, try refreshing the cookies
   - Clear browser cookies and log in again
   - Make sure you're logged into the correct Google account
   - Check if your Gemini Pro subscription is active
""")


async def main():
    """Run all examples"""
    print("🚀 Gemini4Free Examples - Enhanced with Cookie Authentication")
    print("=" * 70)
    
    # Run examples
    await example_1_no_auth()
    await example_2_with_cookie_auth()
    await example_3_multi_turn_with_auth()
    await example_4_streaming_with_auth()
    await example_5_different_models()
    await example_6_native_gemini_format()
    await example_7_how_to_get_cookies()
    
    print("\n" + "=" * 70)
    print("✅ All examples completed!")
    print("\nTo run the server:")
    print("  python server.py")
    print("\nOr using uvicorn directly:")
    print("  uvicorn server:app --host 0.0.0.0 --port 8000 --reload")
    print("\nTo test with your cookies:")
    print("  1. Get your cookies from gemini.google.com")
    print("  2. Use the /v1/auth/cookies endpoint or X-Secure-1PSID header")


if __name__ == "__main__":
    asyncio.run(main())