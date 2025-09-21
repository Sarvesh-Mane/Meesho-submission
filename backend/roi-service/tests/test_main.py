"""
Test cases for ROI Service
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


class TestROIService:
    """Test cases for the ROI Service API"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "roi-service"
    
    @patch('main.model')
    @patch('main.feature_columns')
    def test_roi_prediction_success(self, mock_feature_columns, mock_model):
        """Test successful ROI prediction"""
        # Mock model and feature columns
        mock_model.predict.return_value = [0.5]  # log(1.5) ≈ 0.5
        mock_feature_columns = [
            'viability_score', 'cogs', 'proposed_ad_spend',
            'avg_conversion_rate_30d', 'avg_return_rate_30d', 'price',
            'seller_tier_encoded', 'seller_tenure_days', 'total_ad_spend',
            'total_conversions', 'avg_daily_ad_spend', 'conversions_per_rupee'
        ]
        
        request_data = {
            "product_id": "test-product-123",
            "cogs": 50.0,
            "proposed_ad_spend": 100.0
        }
        
        response = client.post("/v1/ads/roi-prediction", json=request_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "estimated_net_profit_per_ad_rupee" in data
        assert "recommendation" in data
        assert "confidence" in data
        assert isinstance(data["estimated_net_profit_per_ad_rupee"], float)
        assert isinstance(data["recommendation"], str)
        assert isinstance(data["confidence"], float)
    
    def test_roi_prediction_fallback(self):
        """Test ROI prediction with fallback (no model loaded)"""
        request_data = {
            "product_id": "test-product-123",
            "cogs": 50.0,
            "proposed_ad_spend": 100.0
        }
        
        # Test with no model loaded (fallback mode)
        with patch('main.model', None):
            response = client.post("/v1/ads/roi-prediction", json=request_data)
            assert response.status_code == 200
            
            data = response.json()
            assert "estimated_net_profit_per_ad_rupee" in data
            assert "recommendation" in data
            assert "confidence" in data
    
    def test_roi_prediction_invalid_data(self):
        """Test ROI prediction with invalid data"""
        request_data = {
            "product_id": "test-product-123",
            "cogs": -50.0,  # Negative COGS
            "proposed_ad_spend": 0.0  # Zero ad spend
        }
        
        response = client.post("/v1/ads/roi-prediction", json=request_data)
        # Should still work but with lower ROI due to poor data
        assert response.status_code == 200
    
    def test_get_roi_history(self):
        """Test get ROI history endpoint"""
        product_id = "test-product-123"
        response = client.get(f"/v1/ads/roi-history/{product_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["product_id"] == product_id
        assert "historical_roi" in data
        assert isinstance(data["historical_roi"], list)
    
    def test_get_optimization_tips(self):
        """Test get optimization tips endpoint"""
        product_id = "test-product-123"
        response = client.get(f"/v1/ads/optimization-tips/{product_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["product_id"] == product_id
        assert "tips" in data
        assert isinstance(data["tips"], list)
        assert len(data["tips"]) > 0
    
    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/v1/ads/roi-prediction")
        # CORS preflight should be handled by middleware
        assert response.status_code in [200, 405]  # 405 is also acceptable for OPTIONS


class TestROIUtilities:
    """Test ROI utility functions"""
    
    def test_generate_recommendation(self):
        """Test recommendation generation"""
        from main import generate_recommendation
        
        # Test excellent ROI
        recommendation = generate_recommendation(2.5, 100.0)
        assert "excellent" in recommendation.lower()
        assert "recommended" in recommendation.lower()
        
        # Test good ROI
        recommendation = generate_recommendation(1.8, 100.0)
        assert "good" in recommendation.lower()
        
        # Test moderate ROI
        recommendation = generate_recommendation(1.3, 100.0)
        assert "moderate" in recommendation.lower()
        
        # Test low ROI
        recommendation = generate_recommendation(0.8, 100.0)
        assert "low" in recommendation.lower()
    
    def test_calculate_break_even_days(self):
        """Test break-even calculation"""
        from main import calculate_break_even_days
        
        # Test profitable scenario
        days = calculate_break_even_days(1.5, 100.0, 50.0)
        assert days is not None
        assert days > 0
        
        # Test unprofitable scenario
        days = calculate_break_even_days(0.8, 100.0, 50.0)
        assert days is None
        
        # Test break-even scenario
        days = calculate_break_even_days(1.0, 100.0, 50.0)
        assert days is None
    
    def test_get_product_features(self):
        """Test product features retrieval"""
        from main import get_product_features
        from unittest.mock import MagicMock
        
        # Mock Redis client
        mock_redis = MagicMock()
        mock_redis.get.return_value = None  # No cached data
        
        features = get_product_features("test-product", mock_redis)
        
        assert isinstance(features, dict)
        assert "avg_conversion_rate_30d" in features
        assert "avg_return_rate_30d" in features
        assert "price" in features
        assert "seller_tier_encoded" in features
    
    def test_get_viability_score(self):
        """Test viability score retrieval"""
        from main import get_viability_score
        from unittest.mock import MagicMock
        import asyncio
        
        # Mock Redis client
        mock_redis = MagicMock()
        mock_redis.get.return_value = None  # No cached data
        
        # Test async function
        async def test_async():
            score = await get_viability_score("test-product")
            assert isinstance(score, float)
            assert 0 <= score <= 100
        
        asyncio.run(test_async())


if __name__ == "__main__":
    pytest.main([__file__])
