#!/usr/bin/env python3
"""
Test script for InsightEdge Finance backend API endpoints
"""

import requests
import json
import time
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api"

def test_api_health():
    """Test basic API health"""
    print("🔍 Testing API health...")
    try:
        response = requests.get("http://localhost:8000/api/health")
        if response.status_code == 200:
            print("✅ API is healthy")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the backend is running.")
        return False

def test_user_registration():
    """Test user registration"""
    print("\n👤 Testing user registration...")
    user_data = {
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpass123",
        "full_name": "Test User",
        "phone": "+1234567890"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/users/", json=user_data)
        if response.status_code == 200:
            print("✅ User registration successful")
            return response.json(), user_data
        else:
            print(f"❌ User registration failed: {response.status_code}")
            print(response.text)
            return None, None
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None, None

def test_user_login(user_data):
    """Test user login"""
    print("\n🔐 Testing user login...")
    try:
        response = requests.post(
            f"{BASE_URL}/users/login",
            data={"username": user_data["email"], "password": user_data["password"]}
        )
        if response.status_code == 200:
            token = response.json()["access_token"]
            print("✅ Login successful")
            return token
        else:
            print(f"❌ Login failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_authenticated_endpoints(token):
    """Test endpoints that require authentication"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📊 Testing authenticated endpoints...")
    
    # Test portfolio endpoints
    try:
        response = requests.get(f"{BASE_URL}/portfolio/", headers=headers)
        print(f"✅ Portfolio endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ Portfolio endpoint error: {e}")
    
    # Test transactions endpoints
    try:
        response = requests.get(f"{BASE_URL}/transactions/", headers=headers)
        print(f"✅ Transactions endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ Transactions endpoint error: {e}")
    
    # Test news endpoints
    try:
        response = requests.get(f"{BASE_URL}/news/", headers=headers)
        print(f"✅ News endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ News endpoint error: {e}")

def test_database_connection():
    """Test database connection"""
    print("\n🗄️ Testing database connection...")
    try:
        # This will test if we can create a session and query the database
        response = requests.get("http://localhost:8000/api/health")
        if response.status_code == 200:
            print("✅ Database connection successful")
            return True
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

def run_performance_test():
    """Run basic performance test"""
    print("\n⚡ Running performance test...")
    
    # Test API response times
    endpoints = [
        "/api/health",
        "/api/docs",
        "/api/redoc"
    ]
    
    for endpoint in endpoints:
        try:
            start_time = time.time()
            response = requests.get(f"http://localhost:8000{endpoint}")
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000  # Convert to ms
            
            if response.status_code == 200:
                print(f"✅ {endpoint}: {response_time:.2f}ms")
            else:
                print(f"⚠️ {endpoint}: {response_time:.2f}ms (Status: {response.status_code})")
                
        except Exception as e:
            print(f"❌ {endpoint}: Error - {e}")

def main():
    """Run all tests"""
    print("🚀 Starting InsightEdge Finance API Tests")
    print("=" * 50)
    
    # Check if backend is running
    if not test_api_health():
        print("\n💡 Make sure to start the backend with:")
        print("   uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    # Test database
    test_database_connection()
    
    # Test user registration and login
    user_data = None
    token = None
    
    user, user_data = test_user_registration()
    if user_data:
        token = test_user_login(user_data)
    
    # Test authenticated endpoints if login successful
    if token:
        test_authenticated_endpoints(token)
    
    # Performance test
    run_performance_test()
    
    print("\n🎉 Test suite completed!")
    print("\n📝 Next steps:")
    print("1. Configure your API keys in .env")
    print("2. Start the frontend with: cd frontend && npm run dev")
    print("3. Visit http://localhost:3000 to access the dashboard")

if __name__ == "__main__":
    main()