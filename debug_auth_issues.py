#!/usr/bin/env python3
"""
Debug authentication issues
"""

import requests
import json
import sys

def test_backend_health():
    """Test if backend is responding"""
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        print(f"✓ Backend Health: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"✗ Backend Health Failed: {e}")
        return False

def test_registration():
    """Test registration with debug info"""
    test_user = {
        "username": "debuguser",
        "email": "debug@test.com",
        "password": "debug123",
        "role": "student"
    }
    
    try:
        print(f"\n--- Testing Registration ---")
        print(f"Sending: {json.dumps(test_user, indent=2)}")
        
        response = requests.post(
            'http://localhost:5000/api/auth/register',
            json=test_user,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        try:
            response_data = response.json()
            print(f"Response: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Raw Response: {response.text}")
        
        return response.status_code == 201
        
    except Exception as e:
        print(f"✗ Registration Test Failed: {e}")
        return False

def test_admin_login():
    """Test admin login"""
    admin_creds = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        print(f"\n--- Testing Admin Login ---")
        print(f"Sending: {json.dumps(admin_creds, indent=2)}")
        
        response = requests.post(
            'http://localhost:5000/api/auth/login',
            json=admin_creds,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"Response: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Raw Response: {response.text}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"✗ Admin Login Test Failed: {e}")
        return False

def test_database_users():
    """Check what users exist in database"""
    try:
        print(f"\n--- Checking Database Users ---")
        response = requests.get('http://localhost:5000/api/test', timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Users in database: {data.get('users_count', 0)}")
            for user in data.get('users', []):
                print(f"  - {user['username']} ({user['role']}) - {user['email']}")
        else:
            print(f"Cannot check users: {response.status_code}")
            
    except Exception as e:
        print(f"Cannot check database: {e}")

def main():
    print("Authentication Debug Tool")
    print("=" * 40)
    
    # Test backend health
    if not test_backend_health():
        print("\n❌ Backend is not running properly!")
        print("Please start the backend with: start_working_backend.bat")
        return False
    
    # Check database users
    test_database_users()
    
    # Test registration
    reg_success = test_registration()
    
    # Test admin login
    login_success = test_admin_login()
    
    print(f"\n" + "=" * 40)
    print("RESULTS:")
    print(f"Registration: {'✓ PASS' if reg_success else '✗ FAIL'}")
    print(f"Admin Login: {'✓ PASS' if login_success else '✗ FAIL'}")
    
    if not reg_success or not login_success:
        print(f"\n❌ Issues found!")
        print("Troubleshooting steps:")
        print("1. Make sure you're using: start_working_backend.bat")
        print("2. Check if admin user exists in database")
        print("3. Try deleting exam_system.db and restart")
        print("4. Check backend console for error messages")
    else:
        print(f"\n✅ Authentication is working!")
        print("The issue might be in the frontend. Check browser console.")
    
    return reg_success and login_success

if __name__ == "__main__":
    success = main()
    input("\nPress Enter to exit...")
    sys.exit(0 if success else 1)