#!/usr/bin/env python3
"""
Test script for Gemini4Free integration
Verifies the service is running and responds correctly
"""

import requests
import json
import sys
import time
from datetime import datetime

# Configuration
GEMINI4FREE_URL = "http://localhost:8001"
TEST_PROMPT = "What is the capital of France? Please respond with a single sentence."

def print_test_header(test_name):
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"{'='*60}")

def print_result(status, message, details=None):
    timestamp = datetime.now().strftime("%H:%M:%S")
    status_symbol = "PASS" if status else "FAIL"
    print(f"[{timestamp}] {status_symbol}: {message}")
    if details:
        print(f"  Details: {details}")

def test_health_endpoint():
    """Test the health endpoint"""
    print_test_header("Health Endpoint Check")
    
    try:
        response = requests.get(f"{GEMINI4FREE_URL}/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print_result(True, "Health endpoint responding correctly")
                print(f"  Service: {data.get('service', 'unknown')}")
                print(f"  Timestamp: {data.get('timestamp', 'unknown')}")
                return True
            else:
                print_result(False, "Health endpoint returned unhealthy status", data)
                return False
        else:
            print_result(False, f"Health endpoint returned status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_result(False, "Cannot connect to Gemini4Free service", 
                    "Make sure docker-compose is running: docker-compose up -d")
        return False
    except Exception as e:
        print_result(False, "Health check failed", str(e))
        return False

def test_openai_compatible_endpoint():
    """Test the OpenAI-compatible chat completions endpoint"""
    print_test_header("OpenAI-Compatible Endpoint")
    
    payload = {
        "model": "gemini-2.5-flash",
        "messages": [
            {"role": "user", "content": TEST_PROMPT}
        ],
        "temperature": 0.1,
        "max_tokens": 150
    }
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{GEMINI4FREE_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        end_time = time.time()
        
        latency = round((end_time - start_time) * 1000, 2)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check response structure
            if "choices" in data and len(data["choices"]) > 0:
                content = data["choices"][0].get("message", {}).get("content", "")
                if content:
                    print_result(True, f"OpenAI endpoint working (latency: {latency}ms)")
                    print(f"  Response: {content[:100]}...")
                    print(f"  Model: {data.get('model', 'unknown')}")
                    print(f"  Usage: {json.dumps(data.get('usage', {}), indent=2)}")
                    return True
                else:
                    print_result(False, "Response missing content", data)
                    return False
            else:
                print_result(False, "Invalid response structure", data)
                return False
        else:
            print_result(False, f"Endpoint returned status {response.status_code}", 
                        response.text[:200])
            return False
            
    except requests.exceptions.Timeout:
        print_result(False, "Request timed out", "Service may be slow or unresponsive")
        return False
    except Exception as e:
        print_result(False, "OpenAI endpoint test failed", str(e))
        return False

def test_gemini_native_endpoint():
    """Test the Gemini-native generateContent endpoint"""
    print_test_header("Gemini-Native Endpoint")
    
    payload = {
        "contents": [{
            "parts": [{
                "text": TEST_PROMPT
            }]
        }]
    }
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{GEMINI4FREE_URL}/v1beta/models/gemini-2.5-flash:generateContent",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        end_time = time.time()
        
        latency = round((end_time - start_time) * 1000, 2)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check Gemini response structure
            if "candidates" in data and len(data["candidates"]) > 0:
                content = data["candidates"][0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if content:
                    print_result(True, f"Gemini-native endpoint working (latency: {latency}ms)")
                    print(f"  Response: {content[:100]}...")
                    return True
                else:
                    print_result(False, "Response missing content", data)
                    return False
            else:
                print_result(False, "Invalid Gemini response structure", data)
                return False
        else:
            print_result(False, f"Endpoint returned status {response.status_code}", 
                        response.text[:200])
            return False
            
    except requests.exceptions.Timeout:
        print_result(False, "Request timed out", "Service may be slow or unresponsive")
        return False
    except Exception as e:
        print_result(False, "Gemini-native endpoint test failed", str(e))
        return False

def test_different_models():
    """Test different Gemini models"""
    print_test_header("Testing Different Models")
    
    models = ["gemini-2.5-flash", "gemini-2.5-pro"]
    results = []
    
    for model in models:
        print(f"\nTesting model: {model}")
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": f"What model are you? Please respond with just the model name."}
            ],
            "temperature": 0.1
        }
        
        try:
            response = requests.post(
                f"{GEMINI4FREE_URL}/v1/chat/completions",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0].get("message", {}).get("content", "")
                print_result(True, f"Model {model} responding", f"Response: {content[:50]}...")
                results.append(True)
            else:
                print_result(False, f"Model {model} failed", f"Status: {response.status_code}")
                results.append(False)
                
        except Exception as e:
            print_result(False, f"Model {model} test failed", str(e))
            results.append(False)
    
    return all(results)

def test_error_handling():
    """Test error handling with invalid requests"""
    print_test_header("Error Handling")
    
    # Test invalid model
    payload = {
        "model": "invalid-model-name",
        "messages": [{"role": "user", "content": "Test"}]
    }
    
    try:
        response = requests.post(
            f"{GEMINI4FREE_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code != 200:
            print_result(True, "Properly handles invalid model names", 
                        f"Status: {response.status_code}")
            return True
        else:
            print_result(False, "Should have failed with invalid model")
            return False
            
    except Exception as e:
        print_result(False, "Error handling test failed", str(e))
        return False

def test_streaming():
    """Test streaming responses"""
    print_test_header("Streaming Responses")
    
    payload = {
        "model": "gemini-2.5-flash",
        "messages": [{"role": "user", "content": "Count from 1 to 5 slowly."}],
        "stream": True,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(
            f"{GEMINI4FREE_URL}/v1/chat/completions",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
            stream=True
        )
        
        if response.status_code == 200:
            # Check if we get streaming data
            chunk_count = 0
            for line in response.iter_lines():
                if line:
                    chunk_count += 1
                    if chunk_count >= 2:  # At least 2 chunks
                        break
            
            if chunk_count >= 2:
                print_result(True, f"Streaming working ({chunk_count} chunks received)")
                return True
            else:
                print_result(False, "Streaming not working properly", 
                            f"Only {chunk_count} chunks received")
                return False
        else:
            print_result(False, f"Streaming endpoint returned {response.status_code}")
            return False
            
    except Exception as e:
        print_result(False, "Streaming test failed", str(e))
        return False

def main():
    """Run all tests"""
    print("\nStarting Gemini4Free Integration Tests")
    print(f"Testing against: {GEMINI4FREE_URL}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all tests
    tests = [
        ("Health Endpoint", test_health_endpoint),
        ("OpenAI-Compatible Endpoint", test_openai_compatible_endpoint),
        ("Gemini-Native Endpoint", test_gemini_native_endpoint),
        ("Different Models", test_different_models),
        ("Error Handling", test_error_handling),
        ("Streaming", test_streaming),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print_test_header(test_name)
            print_result(False, "Test crashed", str(e))
            results.append(False)
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    
    passed = sum(results)
    total = len(results)
    
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("All tests passed! Gemini4Free integration is working correctly.")
        print("\nYou can now use Project Aegis without a Gemini API key!")
        print("Make sure USE_GEMINI4FREE=true is set in your .env file.")
        return 0
    else:
        print("Some tests failed. Please check the logs above.")
        print("\nTroubleshooting steps:")
        print("1. Make sure docker-compose is running: docker-compose ps")
        print("2. Check Gemini4Free logs: docker logs aegis-gemini4free")
        print("3. Verify service is healthy: curl http://localhost:8001/health")
        print("4. Restart services: docker-compose restart")
        return 1

if __name__ == "__main__":
    sys.exit(main())