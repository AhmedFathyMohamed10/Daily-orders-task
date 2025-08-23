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
    
    # Step 1: Get JWT token
    print("\n1. Testing JWT Authentication...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/token/",
            json={"username": "admin", "password": "admin123"}
        )
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data['access']
            print("✅ JWT authentication successful")
            print(f"   Access token: {access_token[:50]}...")
        else:
            print(f"❌ JWT authentication failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ JWT authentication error: {e}")
        return
    
    # Set headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Test customers endpoint
    print("\n2. Testing Customers API...")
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
    
    # Step 3: Test products endpoint
    print("\n3. Testing Products API...")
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
    
    # Step 4: Test orders endpoint
    print("\n4. Testing Orders API...")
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
    
    # Step 5: Test special endpoints
    print("\n5. Testing Special Endpoints...")
    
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
    
    # Step 6: Test admin interface
    print("\n6. Testing Admin Interface...")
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
