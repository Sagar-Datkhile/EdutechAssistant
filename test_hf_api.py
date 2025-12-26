#!/usr/bin/env python3
"""
Test Hugging Face API directly to diagnose issues
"""

import os
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv('python-backend/.env')

def test_huggingface_api():
    """Test Hugging Face API with different models"""
    
    token = os.getenv('HUGGINGFACE_TOKEN')
    print(f"🔑 Token available: {'Yes' if token else 'No'}")
    if token:
        print(f"🔑 Token preview: {token[:10]}...{token[-5:]}")
    
    # Test models (from simple to complex)
    models = [
        {
            "name": "GPT-2 (Basic)",
            "url": "https://api-inference.huggingface.co/models/gpt2",
            "requires_auth": False
        },
        {
            "name": "DistilGPT-2",
            "url": "https://api-inference.huggingface.co/models/distilgpt2", 
            "requires_auth": False
        },
        {
            "name": "T5-Small",
            "url": "https://api-inference.huggingface.co/models/t5-small",
            "requires_auth": False
        }
    ]
    
    # Add authenticated model if token available
    if token:
        models.append({
            "name": "Llama-2-7b-chat",
            "url": "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf",
            "requires_auth": True
        })
    
    test_prompt = "Explain photosynthesis in simple terms:"
    
    print(f"\n🧪 Testing with prompt: '{test_prompt}'")
    print("=" * 60)
    
    for model in models:
        print(f"\n🔄 Testing {model['name']}")
        print("-" * 40)
        
        try:
            # Prepare headers
            headers = {}
            if model['requires_auth'] and token:
                headers["Authorization"] = f"Bearer {token}"
            
            # Prepare payload
            payload = {
                "inputs": test_prompt,
                "parameters": {
                    "max_new_tokens": 100,
                    "temperature": 0.7,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            print(f"📡 Making request to: {model['url']}")
            print(f"🔐 Using auth: {'Yes' if headers else 'No'}")
            
            # Make request
            response = requests.post(
                model['url'],
                headers=headers,
                json=payload,
                timeout=30
            )
            
            print(f"📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    print(f"📋 Response Type: {type(result)}")
                    
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '')
                        print(f"✅ Success! Generated {len(generated_text)} characters")
                        print(f"📝 Preview: {generated_text[:150]}...")
                    elif isinstance(result, dict):
                        generated_text = result.get('generated_text', '')
                        if generated_text:
                            print(f"✅ Success! Generated {len(generated_text)} characters")
                            print(f"📝 Preview: {generated_text[:150]}...")
                        else:
                            print(f"⚠️ Empty response: {result}")
                    else:
                        print(f"⚠️ Unexpected format: {result}")
                        
                except json.JSONDecodeError as e:
                    print(f"❌ JSON decode error: {e}")
                    print(f"📄 Raw response: {response.text[:200]}...")
                    
            elif response.status_code == 503:
                print("⏳ Model is loading...")
                try:
                    result = response.json()
                    estimated_time = result.get('estimated_time', 'unknown')
                    print(f"⏱️ Estimated loading time: {estimated_time}")
                except:
                    print("📄 Raw 503 response:", response.text[:200])
                    
            elif response.status_code == 401:
                print("🔒 Authentication failed - check your token")
                
            elif response.status_code == 404:
                print("🔍 Model not found - check the URL")
                
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"📄 Response: {response.text[:200]}...")
                
        except requests.exceptions.Timeout:
            print("⏰ Request timed out")
            
        except requests.exceptions.ConnectionError:
            print("🔌 Connection error - check internet connection")
            
        except Exception as e:
            print(f"💥 Unexpected error: {str(e)}")

def test_simple_request():
    """Test the simplest possible request"""
    print("\n" + "=" * 60)
    print("🧪 Testing Simple Request (No Auth)")
    print("=" * 60)
    
    try:
        url = "https://api-inference.huggingface.co/models/gpt2"
        payload = {"inputs": "The capital of France is"}
        
        print(f"📡 URL: {url}")
        print(f"📦 Payload: {payload}")
        
        response = requests.post(url, json=payload, timeout=20)
        
        print(f"📊 Status: {response.status_code}")
        print(f"📄 Response: {response.text[:300]}...")
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                generated = result[0].get('generated_text', '')
                print(f"✅ Generated: {generated}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Hugging Face API Test")
    print("=" * 60)
    
    test_simple_request()
    test_huggingface_api()
    
    print("\n" + "=" * 60)
    print("🏁 Test Complete!")
    print("\nIf all models failed:")
    print("1. Check internet connection")
    print("2. Verify Hugging Face token is valid")
    print("3. Try again later (models may be overloaded)")
    print("4. Check Hugging Face status page")