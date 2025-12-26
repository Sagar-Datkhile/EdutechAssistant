#!/usr/bin/env python3
"""
Minimal working app to test basic functionality
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

# In-memory user storage for testing
users = []

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'Minimal exam system API is running',
        'users_count': len(users)
    }), 200

@app.route('/api/auth/register', methods=['POST', 'OPTIONS'])
def register():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        print(f"Received registration data: {data}")
        
        # Basic validation
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['username', 'email', 'password', 'role']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if user exists
        for user in users:
            if user['username'] == data['username']:
                return jsonify({'error': 'Username already exists'}), 400
            if user['email'] == data['email']:
                return jsonify({'error': 'Email already exists'}), 400
        
        # Create user
        new_user = {
            'id': len(users) + 1,
            'username': data['username'],
            'email': data['email'],
            'role': data['role'],
            'created_at': '2024-01-01T00:00:00'
        }
        
        users.append(new_user)
        
        print(f"User created successfully: {new_user}")
        
        return jsonify({
            'message': 'User registered successfully',
            'user': new_user
        }), 201
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        print(f"Received login data: {data}")
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password are required'}), 400
        
        # Find user
        user = None
        for u in users:
            if u['username'] == data['username']:
                user = u
                break
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # For testing, accept any password
        return jsonify({
            'access_token': 'test-token-123',
            'user': user
        }), 200
        
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/test', methods=['GET'])
def test_endpoint():
    return jsonify({
        'message': 'Test endpoint working',
        'users': users
    }), 200

if __name__ == '__main__':
    print("=" * 50)
    print("MINIMAL EXAM SYSTEM - TESTING MODE")
    print("=" * 50)
    print("Server starting on: http://localhost:5000")
    print("Health check: http://localhost:5000/api/health")
    print("Test endpoint: http://localhost:5000/api/test")
    print("=" * 50)
    print("This is a minimal version for testing connectivity.")
    print("If this works, we can then fix the full version.")
    print("=" * 50)
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Error starting server: {e}")
        print("\nPossible issues:")
        print("1. Port 5000 is already in use")
        print("2. Python Flask is not installed")
        print("3. Firewall is blocking the port")
        input("\nPress Enter to exit...")