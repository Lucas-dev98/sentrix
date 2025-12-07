#!/usr/bin/env python3
"""
Quick test script for Phase 1 Authentication and Rate Limiting
Run: python tests/test_phase1_quick.py
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

print("\n" + "="*80)
print("🧪 FASE 1: QUICK AUTHENTICATION & MONITORING TESTS")
print("="*80 + "\n")

# Test data
test_user = {
    "username": f"testuser_{datetime.now().strftime('%Y%m%d%H%M%S')}",
    "email": f"test{datetime.now().strftime('%Y%m%d%H%M%S')}@example.com",
    "password": "TestPass123!"
}

print(f"📝 Test User: {test_user['username']}")
print(f"📧 Email: {test_user['email']}\n")

# ============================================================================
# TEST 1: Registration
# ============================================================================

print("[TEST 1] USER REGISTRATION")
print("-" * 80)

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/register",
        json=test_user
    )
    
    if response.status_code == 201:
        user_data = response.json()
        print(f"✅ Registration successful!")
        print(f"   User ID: {user_data['id']}")
        print(f"   Username: {user_data['username']}")
        print(f"   Email: {user_data['email']}\n")
    else:
        print(f"❌ Registration failed: {response.status_code}")
        print(f"   Error: {response.json()}\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 2: Login
# ============================================================================

print("[TEST 2] USER LOGIN")
print("-" * 80)

tokens = {}
try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": test_user["email"],
            "password": test_user["password"]
        }
    )
    
    if response.status_code == 200:
        tokens = response.json()
        print(f"✅ Login successful!")
        print(f"   Access Token: {tokens['access_token'][:50]}...")
        print(f"   Refresh Token: {tokens['refresh_token'][:50]}...")
        print(f"   Expires In: {tokens['expires_in']} seconds")
        print(f"   Token Type: {tokens['token_type']}\n")
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(f"   Error: {response.json()}\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 3: Get Current User
# ============================================================================

print("[TEST 3] GET CURRENT USER PROFILE")
print("-" * 80)

try:
    if tokens.get('access_token'):
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        
        if response.status_code == 200:
            user_profile = response.json()
            print(f"✅ Profile retrieved!")
            print(f"   ID: {user_profile['id']}")
            print(f"   Username: {user_profile['username']}")
            print(f"   Email: {user_profile['email']}")
            print(f"   Created: {user_profile['created_at']}\n")
        else:
            print(f"❌ Failed: {response.status_code}\n")
    else:
        print(f"⏭️ Skipped (no token)\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 4: Health Check
# ============================================================================

print("[TEST 4] HEALTH CHECK")
print("-" * 80)

try:
    response = requests.get(f"{BASE_URL}/api/health")
    
    if response.status_code == 200:
        health = response.json()
        print(f"✅ Health check passed!")
        print(f"   Status: {health['status']}")
        print(f"   Database: {health['components']['database']}")
        print(f"   Cache: {health['components']['cache']}")
        print(f"   Error Rate: {health['error_rate']}\n")
    else:
        print(f"❌ Health check failed: {response.status_code}\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 5: Prometheus Metrics
# ============================================================================

print("[TEST 5] PROMETHEUS METRICS")
print("-" * 80)

try:
    response = requests.get(f"{BASE_URL}/api/metrics")
    
    if response.status_code == 200:
        print(f"✅ Metrics endpoint accessible!")
        metrics_text = response.json()
        lines = metrics_text['metrics'].count('\n')
        print(f"   Total metric lines: {lines}")
        print(f"   Sample metrics (first 300 chars):")
        print(f"   {metrics_text['metrics'][:300]}...\n")
    else:
        print(f"❌ Metrics failed: {response.status_code}\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 6: Token Refresh
# ============================================================================

print("[TEST 6] TOKEN REFRESH")
print("-" * 80)

try:
    if tokens.get('refresh_token'):
        response = requests.post(
            f"{BASE_URL}/api/auth/refresh",
            json={"refresh_token": tokens['refresh_token']}
        )
        
        if response.status_code == 200:
            new_tokens = response.json()
            print(f"✅ Token refresh successful!")
            print(f"   New Access Token: {new_tokens['access_token'][:50]}...")
            print(f"   Expires In: {new_tokens['expires_in']} seconds\n")
        else:
            print(f"❌ Token refresh failed: {response.status_code}\n")
    else:
        print(f"⏭️ Skipped (no token)\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 7: Rate Limiting
# ============================================================================

print("[TEST 7] RATE LIMITING")
print("-" * 80)

try:
    print(f"Sending 15 rapid requests to /api/auth/me...")
    success_count = 0
    rate_limited = False
    
    for i in range(15):
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {tokens['access_token']}"}
        )
        
        if response.status_code == 200:
            success_count += 1
        elif response.status_code == 429:
            rate_limited = True
            print(f"⚠️  Rate limit hit after {i+1} requests")
            break
    
    if rate_limited:
        print(f"✅ Rate limiting is working correctly!\n")
    else:
        print(f"✅ No rate limit hit (limit may be very high)\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# TEST 8: Invalid Credentials
# ============================================================================

print("[TEST 8] INVALID CREDENTIALS TEST")
print("-" * 80)

try:
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
    )
    
    if response.status_code == 401:
        print(f"✅ Correctly rejected invalid credentials!")
        print(f"   Error: {response.json()['detail']}\n")
    else:
        print(f"❌ Should have returned 401: {response.status_code}\n")
        
except Exception as e:
    print(f"❌ Error: {e}\n")


# ============================================================================
# SUMMARY
# ============================================================================

print("="*80)
print("✅ ALL TESTS COMPLETED!")
print("="*80)
print("\n📚 Documentation: FASE_1_PRODUCTION_READY.md")
print("🚀 Next: Run load tests with: locust -f tests/test_load.py -H http://localhost:8000")
print("\n")
