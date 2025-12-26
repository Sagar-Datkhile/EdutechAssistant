#!/usr/bin/env python3
"""
Quick test for machine learning content generation
"""

import sys
import os
sys.path.append('python-backend/services')

from dotenv import load_dotenv
load_dotenv('python-backend/.env')

from ai_study_assistant import AIStudyAssistant

def test_ml_content():
    print("Testing Machine Learning Content Generation")
    print("=" * 50)
    
    assistant = AIStudyAssistant()
    
    # Test machine learning topic
    topic = "Machine Learning"
    print(f"Generating content for: {topic}")
    
    content = assistant.generate_study_content(topic)
    
    print(f"\nGenerated content length: {len(content)}")
    print(f"Content type: {'AI-Generated' if 'AI-Generated Content' in content else 'Fallback'}")
    
    print("\nContent preview:")
    print("-" * 30)
    print(content[:500] + "..." if len(content) > 500 else content)
    
    # Check if it's the proper ML content
    if "algorithms" in content.lower() and "data" in content.lower():
        print("\n✅ Content appears to be ML-specific")
    else:
        print("\n⚠️  Content may be generic")

if __name__ == "__main__":
    test_ml_content()