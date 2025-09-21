#!/usr/bin/env python3
"""
Test script to verify Seller Intelligence Suite setup
"""

import requests
import time
import json
import sys
from typing import Dict, Any

def test_service_health(service_name: str, url: str) -> bool:
    """Test if a service is healthy"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print(f"✅ {service_name} is healthy")
                return True
            else:
                print(f"❌ {service_name} returned unhealthy status")
                return False
        else:
            print(f"❌ {service_name} returned status code {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ {service_name} is not responding: {e}")
        return False

def test_viability_prediction() -> bool:
    """Test viability prediction API"""
    try:
        url = "http://localhost:8001/v1/catalog/viability-score"
        data = {
            "title": "Test Product",
            "description": "A test product for validation",
            "price": 100.0,
            "category_id": "electronics",
            "image_urls": ["https://example.com/image.jpg"],
            "attributes": {},
            "seller_id": "test_seller"
        }
        
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if "viability_score" in result and "suggestions" in result:
                print(f"✅ Viability prediction working (score: {result['viability_score']})")
                return True
            else:
                print("❌ Viability prediction returned invalid response")
                return False
        else:
            print(f"❌ Viability prediction failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Viability prediction request failed: {e}")
        return False

def test_roi_prediction() -> bool:
    """Test ROI prediction API"""
    try:
        url = "http://localhost:8002/v1/ads/roi-prediction"
        data = {
            "product_id": "test_product_123",
            "cogs": 50.0,
            "proposed_ad_spend": 100.0
        }
        
        response = requests.post(url, json=data, timeout=10)
        if response.status_code == 200:
            result = response.json()
            if "estimated_net_profit_per_ad_rupee" in result and "recommendation" in result:
                print(f"✅ ROI prediction working (ROI: {result['estimated_net_profit_per_ad_rupee']:.2f}x)")
                return True
            else:
                print("❌ ROI prediction returned invalid response")
                return False
        else:
            print(f"❌ ROI prediction failed with status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ ROI prediction request failed: {e}")
        return False

def test_mlflow() -> bool:
    """Test MLflow tracking server"""
    try:
        response = requests.get("http://localhost:5000", timeout=5)
        if response.status_code == 200:
            print("✅ MLflow tracking server is accessible")
            return True
        else:
            print(f"❌ MLflow returned status code {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ MLflow is not accessible: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing Seller Intelligence Suite Setup...")
    print("=" * 50)
    
    tests = [
        ("Viability Service Health", lambda: test_service_health("Viability Service", "http://localhost:8001/health")),
        ("ROI Service Health", lambda: test_service_health("ROI Service", "http://localhost:8002/health")),
        ("MLflow Server", test_mlflow),
        ("Viability Prediction", test_viability_prediction),
        ("ROI Prediction", test_roi_prediction)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"   ⚠️  {test_name} failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Seller Intelligence Suite is working correctly.")
        print("\n📋 Next steps:")
        print("1. Start the frontend: cd frontend/seller-panel-components && npm start")
        print("2. Open http://localhost:3000 in your browser")
        print("3. Test the viability checker and ROI advisor components")
        return 0
    else:
        print("❌ Some tests failed. Please check the service logs:")
        print("   docker-compose logs -f")
        return 1

if __name__ == "__main__":
    sys.exit(main())
