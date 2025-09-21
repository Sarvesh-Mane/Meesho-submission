"""
Test cases for Viability Service
"""

import pytest
import json
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Add the parent directory to the path to import main
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app

client = TestClient(app)


class TestViabilityService:
    """Test cases for the Viability Service API"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "viability-service"
    
    @patch('main.model')
    @patch('main.feature_columns')
    def test_viability_prediction_success(self, mock_feature_columns, mock_model):
        """Test successful viability prediction"""
        # Mock model and feature columns
        mock_model.predict_proba.return_value = [[0.3, 0.7]]  # 70% viability
        mock_feature_columns = [
            'description_length', 'title_keyword_count', 'has_brand_name',
            'price_delta_from_category_mean', 'num_images', 'avg_image_resolution',
            'avg_conversion_rate_30d', 'avg_return_rate_30d', 'seller_tier_encoded',
            'lifetime_sales_volume', 'seller_tenure_days', 'price'
        ]
        
        request_data = {
            "title": "Test Product",
            "description": "A test product description",
            "price": 100.0,
            "category_id": "electronics",
            "image_urls": ["https://example.com/image.jpg"],
            "attributes": {},
            "seller_id": "seller123"
        }
        
        response = client.post("/v1/catalog/viability-score", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "viability_score" in data
        assert "suggestions" in data
        assert "confidence" in data
        assert isinstance(data["viability_score"], int)
        assert isinstance(data["suggestions"], list)
        assert isinstance(data["confidence"], float)
    
    def test_viability_prediction_fallback(self):
        """Test viability prediction with fallback (no model loaded)"""
        request_data = {
            "title": "Test Product",
            "description": "A test product description",
            "price": 100.0,
            "category_id": "electronics",
            "image_urls": ["https://example.com/image.jpg"],
            "attributes": {},
            "seller_id": "seller123"
        }
        
        # Test with no model loaded (fallback mode)
        with patch('main.model', None):
            response = client.post("/v1/catalog/viability-score", json=request_data)
            assert response.status_code == 200
            
            data = response.json()
            assert "viability_score" in data
            assert "suggestions" in data
            assert "confidence" in data
    
    def test_viability_prediction_invalid_data(self):
        """Test viability prediction with invalid data"""
        request_data = {
            "title": "",  # Empty title
            "description": "A test product description",
            "price": -100.0,  # Negative price
            "category_id": "electronics",
            "image_urls": [],
            "attributes": {},
            "seller_id": "seller123"
        }
        
        response = client.post("/v1/catalog/viability-score", json=request_data)
        # Should still work but with lower score due to poor data quality
        assert response.status_code == 200
    
    def test_get_product_features(self):
        """Test get product features endpoint"""
        product_id = "test-product-123"
        response = client.get(f"/v1/catalog/features/{product_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["product_id"] == product_id
        assert "features" in data
        assert isinstance(data["features"], dict)
    
    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/v1/catalog/viability-score")
        # CORS preflight should be handled by middleware
        assert response.status_code in [200, 405]  # 405 is also acceptable for OPTIONS


class TestFeatureExtraction:
    """Test feature extraction functions"""
    
    def test_extract_text_features(self):
        """Test text feature extraction"""
        from main import extract_text_features
        
        title = "Amazing Wireless Headphones"
        description = "High-quality wireless headphones with noise cancellation"
        
        features = extract_text_features(title, description)
        
        assert features["description_length"] == len(description)
        assert features["title_keyword_count"] == len(title.split())
        assert features["has_brand_name"] == False  # No brand keywords in this title
    
    def test_extract_price_features(self):
        """Test price feature extraction"""
        from main import extract_price_features
        
        price = 1000.0
        category_id = "electronics"
        
        features = extract_price_features(price, category_id)
        
        assert "price_delta_from_category_mean" in features
        assert isinstance(features["price_delta_from_category_mean"], float)
    
    def test_generate_suggestions(self):
        """Test suggestion generation"""
        from main import generate_suggestions
        
        # Test low viability score
        suggestions = generate_suggestions(25, {
            "description_length": 50,
            "num_images": 1,
            "price_delta_from_category_mean": 0.3
        })
        
        assert len(suggestions) > 0
        assert any("title" in suggestion.lower() for suggestion in suggestions)
        assert any("description" in suggestion.lower() for suggestion in suggestions)
        
        # Test high viability score
        suggestions = generate_suggestions(85, {
            "description_length": 200,
            "num_images": 5,
            "price_delta_from_category_mean": -0.1
        })
        
        assert len(suggestions) > 0
        assert any("good" in suggestion.lower() for suggestion in suggestions)


if __name__ == "__main__":
    pytest.main([__file__])
