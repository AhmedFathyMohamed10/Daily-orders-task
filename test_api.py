#!/usr/bin/env python3
"""
Simple test script to verify all API endpoints work correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    print("🚀 Testing Django REST API - Orders Management System")
    print("=" * 60)
    
    # Step 1: Test User Registration
    print("\n1. Testing User Registration...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/register/",
            json={"username": "testuser1", "email": "test1@example.com", "password": "testpass123"}
        )
        if response.status_code == 201:
            print("✅ User registration successful")
            print("   New user created: testuser")
        else:
            print(f"❌ User registration failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ User registration error: {e}")
    
    # Step 2: Test User Sign-in
    print("\n2. Testing User Sign-in...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/signin/",
            json={"username": "testuser1", "password": "testpass123"}
        )
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data['tokens']['access']
            print("✅ User sign-in successful")
            print(f"   Access token: {access_token[:50]}...")
        else:
            print(f"❌ User sign-in failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return
    except Exception as e:
        print(f"❌ User sign-in error: {e}")
        return
    
    # Set headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 3: Test customers endpoint
    print("\n3. Testing Customers API...")
    try:
        response = requests.get(f"{BASE_URL}/api/customers/", headers=headers)
        if response.status_code == 200:
            print("✅ Customers endpoint working")
            customers = response.json()
            print(f"   Found {len(customers)} customers")
        else:
            print(f"❌ Customers endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Customers endpoint error: {e}")
    
    # Step 4: Test products endpoint
    print("\n4. Testing Products API...")
    try:
        response = requests.get(f"{BASE_URL}/api/products/", headers=headers)
        if response.status_code == 200:
            print("✅ Products endpoint working")
            products = response.json()
            print(f"   Found {len(products)} products")
        else:
            print(f"❌ Products endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Products endpoint error: {e}")
    
    # Step 5: Test orders endpoint
    print("\n5. Testing Orders API...")
    try:
        response = requests.get(f"{BASE_URL}/api/orders/", headers=headers)
        if response.status_code == 200:
            print("✅ Orders endpoint working")
            orders = response.json()
            print(f"   Found {len(orders)} orders")
        else:
            print(f"❌ Orders endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Orders endpoint error: {e}")
    
    # Step 6: Test special endpoints
    print("\n6. Testing Special Endpoints...")
    
    # Test top products
    try:
        response = requests.get(f"{BASE_URL}/api/orders/top_products/", headers=headers)
        if response.status_code == 200:
            print("✅ Top products endpoint working")
        else:
            print(f"❌ Top products endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Top products endpoint error: {e}")
    
    # Test daily sales
    try:
        response = requests.get(f"{BASE_URL}/api/orders/daily_sales/", headers=headers)
        if response.status_code == 200:
            print("✅ Daily sales endpoint working")
        else:
            print(f"❌ Daily sales endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Daily sales endpoint error: {e}")
    
    # Step 7: Test admin interface
    print("\n7. Testing Admin Interface...")
    try:
        response = requests.get(f"{BASE_URL}/admin/")
        if response.status_code == 200:
            print("✅ Admin interface accessible")
        else:
            print(f"❌ Admin interface failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Admin interface error: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 API testing completed!")
    print("\n📋 Next steps:")
    print("   1. Access admin interface: http://localhost:8000/admin/")
    print("      Username: admin, Password: admin123")
    print("   2. Generate test data using the management command:")
    print("      python manage.py generate_test_data")
    print("   3. Test performance with large datasets")
    print("   4. Deploy to GitHub")

if __name__ == "__main__":
    test_api()
