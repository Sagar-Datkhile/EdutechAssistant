#!/usr/bin/env python3
"""
Test the AI Study Assistant directly
"""

import sys
import os
sys.path.append('python-backend')

from dotenv import load_dotenv
load_dotenv('python-backend/.env')

# Import the AI assistant
sys.path.append('python-backend/services')
from ai_study_assistant import AIStudyAssistant

def test_study_content():
    """Test study content generation"""
    print("Testing Study Content Generation...")
    print("=" * 50)
    
    assistant = AIStudyAssistant()
    
    test_topics = [
        "Python Programming",
        "World War II",
        "Photosynthesis",
        "Algebra"
    ]
    
    for topic in test_topics:
        print(f"\nTesting topic: {topic}")
        print("-" * 30)
        
        try:
            content = assistant.generate_study_content(topic)
            print(f"Generated content length: {len(content)}")
            print(f"Content preview:\n{content[:300]}...")
            
            # Check if it's AI-generated or fallback
            if "AI-Generated Content" in content and len(content) > 500:
                print("✅ AI generation successful")
            else:
                print("⚠️  Using fallback content")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def test_chat():
    """Test chat functionality"""
    print("\n\nTesting Chat Functionality...")
    print("=" * 50)
    
    assistant = AIStudyAssistant()
    
    test_messages = [
        ("What is Python?", "Programming"),
        ("How do I study math?", "Mathematics"),
        ("Explain photosynthesis", "Biology"),
        ("Give me examples of algebra", "Mathematics")
    ]
    
    for message, context in test_messages:
        print(f"\nTesting message: {message}")
        print(f"Context: {context}")
        print("-" * 30)
        
        try:
            response = assistant.chat_response(message, context)
            print(f"Response length: {len(response)}")
            print(f"Response: {response}")
            
            if len(response) > 50:
                print("✅ Chat response generated")
            else:
                print("⚠️  Short response")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    print("AI Study Assistant Direct Test")
    print("=" * 60)
    
    # Check environment
    token = os.getenv('HUGGINGFACE_TOKEN')
    print(f"Hugging Face Token: {'Present' if token else 'Missing'}")
    
    if token:
        print(f"Token preview: {token[:10]}...{token[-5:]}")
    
    test_study_content()
    test_chat()
    
    print("\n" + "=" * 60)
    print("Test completed!")

if __name__ == "__main__":
    main()