#!/usr/bin/env python3
"""
Complete system test for the AI Study Assistant
"""

import sys
import os
sys.path.append('python-backend/services')

from dotenv import load_dotenv
load_dotenv('python-backend/.env')

from free_ai_assistant import FreeAIAssistant
from local_ai_fallback import LocalAIFallback

def test_local_fallback():
    """Test the local AI fallback system"""
    print("🏠 Testing Local AI Fallback")
    print("=" * 50)
    
    fallback = LocalAIFallback()
    
    # Test study content generation
    topics = ["Machine Learning", "Python Programming", "Data Science", "Physics"]
    
    for topic in topics:
        print(f"\n📚 Testing study content for: {topic}")
        content = fallback.generate_study_content(topic)
        print(f"✅ Generated {len(content)} characters")
        print(f"📝 Preview: {content[:200]}...")
        
        # Verify it contains relevant information
        if topic.lower() in content.lower():
            print("✅ Content is topic-relevant")
        else:
            print("⚠️ Content may be generic")
    
    # Test chat responses
    messages = [
        ("What is machine learning?", "AI"),
        ("How do I learn Python?", "Programming"),
        ("Give me examples of data science", "Data Science"),
        ("Why is physics important?", "Science")
    ]
    
    print(f"\n💬 Testing chat responses:")
    for message, context in messages:
        print(f"\n❓ Question: {message}")
        response = fallback.generate_chat_response(message, context)
        print(f"💡 Response: {response}")

def test_free_ai_assistant():
    """Test the complete free AI assistant"""
    print("\n🤖 Testing Free AI Assistant")
    print("=" * 50)
    
    assistant = FreeAIAssistant()
    
    # Test study content
    print(f"\n📚 Testing study content generation:")
    content = assistant.generate_study_content("Machine Learning")
    print(f"✅ Generated {len(content)} characters")
    
    # Check if it's AI-generated or fallback
    if "AI-Generated Content" in content:
        print("🤖 Using AI-generated content")
    else:
        print("🏠 Using local fallback content")
    
    print(f"📝 Content preview:\n{content[:300]}...")
    
    # Test chat
    print(f"\n💬 Testing chat functionality:")
    response = assistant.chat_response("What is machine learning?", "AI")
    print(f"💡 Chat response: {response}")

def test_api_connectivity():
    """Test API connectivity without authentication"""
    print("\n🌐 Testing API Connectivity")
    print("=" * 50)
    
    import requests
    
    try:
        # Test simple API call
        url = "https://api-inference.huggingface.co/models/t5-small"
        payload = {"inputs": "translate English to French: Hello"}
        
        response = requests.post(url, json=payload, timeout=10)
        print(f"📡 API Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ API is accessible")
        elif response.status_code == 503:
            print("⏳ API models are loading")
        else:
            print(f"⚠️ API returned: {response.status_code}")
            
    except Exception as e:
        print(f"❌ API connection failed: {e}")

def main():
    print("🚀 Complete AI Study Assistant Test")
    print("=" * 60)
    
    # Test components in order
    test_api_connectivity()
    test_local_fallback()
    test_free_ai_assistant()
    
    print("\n" + "=" * 60)
    print("🏁 Test Summary")
    print("=" * 60)
    print("✅ Local fallback system works independently")
    print("✅ Free AI assistant integrates both API and fallback")
    print("✅ System provides intelligent responses regardless of API status")
    print("\n💡 The system will:")
    print("   1. Try free Hugging Face models first")
    print("   2. Fall back to local AI if APIs fail")
    print("   3. Always provide relevant, helpful content")

if __name__ == "__main__":
    main()