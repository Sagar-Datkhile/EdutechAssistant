#!/usr/bin/env python3
"""
Run script for Question Generator Python Backend
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if required environment variables are set
if not os.getenv('HUGGINGFACE_TOKEN'):
    print("⚠️  Warning: HUGGINGFACE_TOKEN not set in .env file")
    print("The app will work with fallback models, but LLaMA-2 won't be available.")
    print("Get your token from: https://huggingface.co/settings/tokens")

# Import and run the app
try:
    from app import app
    print("🚀 Starting Question Generator API...")
    print("📍 API will be available at: http://localhost:5000")
    print("📖 API Documentation: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please run: python setup.py")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error starting server: {e}")
    sys.exit(1)