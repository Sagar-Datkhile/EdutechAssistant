#!/usr/bin/env python3
"""
Simple test script to verify the backend is working
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"Health Check: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_study_content():
    """Test study content generation"""
    try:
        data = {
            "topic": "Python Programming",
            "source": "topic"
        }
        response = requests.post(f"{BASE_URL}/api/generate-study-content", 
                               json=data, 
                               headers={'Content-Type': 'application/json'})
        print(f"Study Content: {response.status_code}")
        result = response.json()
        if result.get('success'):
            content = result.get('content', '')
            print(f"Generated content length: {len(content)}")
            print(f"Content preview: {content[:200]}...")
            
            # Check if AI generated or fallback
            if 'AI-Generated Content' in content:
                print("✅ AI generation detected")
            else:
                print("⚠️  Using fallback content")
                
        else:
            print(f"Error: {result.get('error')}")
        return response.status_code == 200
    except Exception as e:
        print(f"Study content test failed: {e}")
        return False

def test_chat():
    """Test chat functionality"""
    try:
        data = {
            "message": "What is Python?",
            "context": "Programming",
            "previous_messages": []
        }
        response = requests.post(f"{BASE_URL}/api/chat-with-llama", 
                               json=data, 
                               headers={'Content-Type': 'application/json'})
        print(f"Chat: {response.status_code}")
        result = response.json()
        if result.get('success'):
            chat_response = result.get('response', '')
            print(f"Chat response: {chat_response[:200]}...")
            print(f"Response length: {len(chat_response)}")
        else:
            print(f"Error: {result.get('error')}")
        return response.status_code == 200
    except Exception as e:
        print(f"Chat test failed: {e}")
        return False

def test_debug_ai():
    """Test the debug AI endpoint"""
    try:
        # Test study content
        data = {"type": "study", "topic": "Machine Learning"}
        response = requests.post(f"{BASE_URL}/api/debug-ai", 
                               json=data, 
                               headers={'Content-Type': 'application/json'})
        print(f"Debug AI (Study): {response.status_code}")
        result = response.json()
        if result.get('success'):
            print(f"AI Generated: {result.get('is_ai_generated')}")
            print(f"Content length: {result.get('content_length')}")
        
        # Test chat
        data = {"type": "chat", "message": "Explain machine learning", "context": "AI"}
        response = requests.post(f"{BASE_URL}/api/debug-ai", 
                               json=data, 
                               headers={'Content-Type': 'application/json'})
        print(f"Debug AI (Chat): {response.status_code}")
        result = response.json()
        if result.get('success'):
            print(f"Response length: {result.get('response_length')}")
        
        return True
    except Exception as e:
        print(f"Debug AI test failed: {e}")
        return False

def main():
    print("Testing AI Study Assistant Backend...")
    print("=" * 50)
    
    # Wait a moment for server to be ready
    time.sleep(2)
    
    tests = [
        ("Health Check", test_health),
        ("Study Content Generation", test_study_content),
        ("Chat Functionality", test_chat),
        ("Debug AI Functionality", test_debug_ai)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 30)
        success = test_func()
        results.append((test_name, success))
        print(f"Result: {'✅ PASS' if success else '❌ FAIL'}")
    
    print("\n" + "=" * 50)
    print("SUMMARY:")
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    all_passed = all(result[1] for result in results)
    print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")

if __name__ == "__main__":
    main()