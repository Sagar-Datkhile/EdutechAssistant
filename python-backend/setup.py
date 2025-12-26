#!/usr/bin/env python3
"""
Setup script for Question Generator Python Backend
"""

import subprocess
import sys
import os

def install_requirements():
    """Install Python requirements"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def setup_environment():
    """Setup environment file"""
    if not os.path.exists('.env'):
        print("Setting up environment file...")
        try:
            with open('.env.example', 'r') as example:
                content = example.read()
            with open('.env', 'w') as env_file:
                env_file.write(content)
            print("✅ Environment file created! Please edit .env with your Hugging Face token.")
        except Exception as e:
            print(f"❌ Error creating environment file: {e}")
            return False
    else:
        print("✅ Environment file already exists.")
    return True

def main():
    print("🚀 Setting up Question Generator Python Backend...")
    print("=" * 50)
    
    if not install_requirements():
        sys.exit(1)
    
    if not setup_environment():
        sys.exit(1)
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Edit .env file and add your Hugging Face token")
    print("2. Run: python app.py")
    print("3. The API will be available at http://localhost:5000")

if __name__ == "__main__":
    main()