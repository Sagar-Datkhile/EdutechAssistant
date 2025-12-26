#!/usr/bin/env python3
"""
Test free Hugging Face models without authentication
"""

import requests
import json

def test_free_models():
    """Test completely free models that don't require authentication"""
    
    print("🚀 Testing Free Hugging Face Models")
    print("=" * 50)
    
    # Test models that should work without authentication
    free_models = [
        {
            "name": "T5-Small (Text-to-Text)",
            "url": "https://api-inference.huggingface.co/models/t5-small",
            "payload": {
                "inputs": "translate English to French: Hello, how are you?",
                "parameters": {"max_length": 50}
            }
        },
        {
            "name": "BART-Large-CNN (Summarization)",
            "url": "https://api-inference.huggingface.co/models/facebook/bart-large-cnn",
            "payload": {
                "inputs": "Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data, identify patterns and make decisions with minimal human intervention.",
                "parameters": {"max_length": 50, "min_length": 20}
            }
        },
        {
            "name": "Flan-T5-Base (Text Generation)",
            "url": "https://api-inference.huggingface.co/models/google/flan-t5-base",
            "payload": {
                "inputs": "Explain machine learning in simple terms:",
                "parameters": {"max_length": 100}
            }
        }
    ]
    
    for model in free_models:
        print(f"\n🔄 Testing {model['name']}")
        print("-" * 40)
        
        try:
            print(f"📡 URL: {model['url']}")
            print(f"📦 Input: {model['payload']['inputs'][:50]}...")
            
            # Make request without any authentication
            response = requests.post(
                model['url'],
                json=model['payload'],
                timeout=20
            )
            
            print(f"📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    print(f"📋 Response Type: {type(result)}")
                    
                    if isinstance(result, list) and len(result) > 0:
                        if isinstance(result[0], dict):
                            generated_text = result[0].get('generated_text', '') or result[0].get('summary_text', '')
                            print(f"✅ Success! Generated: {generated_text}")
                        else:
                            print(f"✅ Success! Result: {result[0]}")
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
                    
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"📄 Response: {response.text[:200]}...")
                
        except requests.exceptions.Timeout:
            print("⏰ Request timed out")
            
        except requests.exceptions.ConnectionError:
            print("🔌 Connection error - check internet connection")
            
        except Exception as e:
            print(f"💥 Unexpected error: {str(e)}")

def test_simple_generation():
    """Test the simplest possible text generation"""
    print("\n" + "=" * 50)
    print("🧪 Testing Simple Text Generation")
    print("=" * 50)
    
    try:
        # Try T5-small for simple text generation
        url = "https://api-inference.huggingface.co/models/t5-small"
        payload = {
            "inputs": "summarize: Machine learning is a powerful technology that helps computers learn from data.",
            "parameters": {"max_length": 50}
        }
        
        print(f"📡 URL: {url}")
        print(f"📦 Payload: {payload}")
        
        response = requests.post(url, json=payload, timeout=15)
        
        print(f"📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Response: {result}")
        else:
            print(f"❌ Error: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_simple_generation()
    test_free_models()
    
    print("\n" + "=" * 50)
    print("🏁 Test Complete!")
    print("\nIf models are loading (503 errors):")
    print("- Wait a few minutes and try again")
    print("- Models may take time to 'warm up'")
    print("- Try during off-peak hours")
    print("\nIf all models fail:")
    print("- Check internet connection")
    print("- Hugging Face may be experiencing issues")
    print("- Try again later")