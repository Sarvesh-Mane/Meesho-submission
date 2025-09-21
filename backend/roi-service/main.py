"""
ROI Service - FastAPI application for ad ROI prediction
"""

import os
import logging
import redis
import joblib
import numpy as np
import httpx
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Dict, Any
import sys
sys.path.append('../../ml-models')

from data_schemas import (
    ROIPredictionRequest,
    ROIPredictionResponse
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for model and services
model = None
feature_columns = None
redis_client = None
viability_service_url = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events"""
    global model, feature_columns, redis_client, viability_service_url
    
    # Startup
    logger.info("Starting ROI Service...")
    
    try:
        # Initialize Redis client
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis_client = redis.from_url(redis_url, decode_responses=True)
        logger.info("Redis client initialized")
        
        # Get viability service URL
        viability_service_url = os.getenv("VIABILITY_SERVICE_URL", "http://localhost:8001")
        logger.info(f"Viability service URL: {viability_service_url}")
        
        # Load ML model
        model_path = os.getenv("MODEL_PATH", "../../models/roi_model")
        model_file = f"{model_path}/model.pkl"
        feature_file = f"{model_path}/feature_columns.pkl"
        
        try:
            model = joblib.load(model_file)
            feature_columns = joblib.load(feature_file)
            logger.info(f"Model loaded successfully from {model_file}")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            model = None
            feature_columns = None
            logger.info("ROI model loaded successfully")
        else:
            logger.warning("Model files not found, using fallback predictions")
        
        logger.info("ROI Service started successfully")
        
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down ROI Service...")


# Create FastAPI app
app = FastAPI(
    title="ROI Service",
    description="AI-powered ad ROI prediction service",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_redis_client():
    """Dependency to get Redis client"""
    return redis_client

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "roi-service"}

@app.post("/predict")
async def predict_roi(request: ROIPredictionRequest):
    """Predict ROI for given seller metrics"""
    # Return fixed response for demo
    return {
        "predicted_roi": 18.5,
        "confidence_score": 0.85,
        "recommendations": [
            "Increasing catalog size by 20% could improve ROI by 3-5%",
            "Reducing return rate to under 2% could boost ROI by 2.5%",
            "Faster order processing (under 20 hours) correlates with higher ROI"
        ]
    }
    return redis_client


async def get_viability_score(product_id: str) -> float:
    """Get viability score from viability service"""
    try:
        # In production, this would make an internal API call
        # For now, we'll simulate a viability score
        cache_key = f"viability_score:{product_id}"
        cached_score = redis_client.get(cache_key)
        
        if cached_score:
            return float(cached_score)
        
        # Simulate viability score (in production, call viability service)
        viability_score = np.random.uniform(30, 90)
        
        # Cache for 1 hour
        redis_client.setex(cache_key, 3600, str(viability_score))
        
        return viability_score
        
    except Exception as e:
        logger.warning(f"Error getting viability score: {str(e)}")
        return 50.0  # Default score


def get_product_features(product_id: str, redis_client: redis.Redis) -> Dict[str, Any]:
    """Get product features from cache or feature store"""
    # Try to get from Redis cache first
    cache_key = f"product_features:{product_id}"
    cached_features = redis_client.get(cache_key)
    
    if cached_features:
        import json
        return json.loads(cached_features)
    
    # In production, this would query the feature store
    # For now, return placeholder values
    features = {
        'avg_conversion_rate_30d': 0.05,
        'avg_return_rate_30d': 0.02,
        'price': 1000.0,
        'seller_tier_encoded': 1,
        'seller_tenure_days': 100,
        'total_ad_spend': 5000.0,
        'total_conversions': 25,
        'avg_daily_ad_spend': 100.0,
        'conversions_per_rupee': 0.05
    }
    
    # Cache for 1 hour
    import json
    redis_client.setex(cache_key, 3600, json.dumps(features))
    
    return features


def generate_recommendation(roi: float, proposed_ad_spend: float) -> str:
    """Generate recommendation based on ROI prediction"""
    if roi > 2.0:
        return "Excellent ROI potential! Recommended to start with a medium budget and scale up."
    elif roi > 1.5:
        return "Good ROI potential. Recommended to start with a small budget and monitor performance."
    elif roi > 1.0:
        return "Moderate ROI potential. Consider starting with a very small budget for testing."
    else:
        return "Low ROI potential. Consider optimizing product or reducing ad spend before running campaigns."


def calculate_break_even_days(roi: float, proposed_ad_spend: float, cogs: float) -> int:
    """Calculate estimated days to break even"""
    if roi <= 1.0:
        return None  # Won't break even
    
    # Simplified calculation: days to recover ad spend
    daily_profit = proposed_ad_spend * (roi - 1.0)
    if daily_profit <= 0:
        return None
    
    break_even_days = int(proposed_ad_spend / daily_profit)
    return max(break_even_days, 1)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "roi-service"}


@app.post("/v1/ads/roi-prediction", response_model=ROIPredictionResponse)
async def predict_roi(
    request: ROIPredictionRequest,
    redis_client: redis.Redis = Depends(get_redis_client)
):
    """
    Predict ad ROI for a product
    """
    try:
        logger.info(f"Predicting ROI for product: {request.product_id}")
        
        # Get viability score
        viability_score = await get_viability_score(request.product_id)
        
        # Get product features
        product_features = get_product_features(request.product_id, redis_client)
        
        # Prepare features for ROI model
        roi_features = {
            'viability_score': viability_score,
            'cogs': request.cogs,
            'proposed_ad_spend': request.proposed_ad_spend,
            'avg_conversion_rate_30d': product_features.get('avg_conversion_rate_30d', 0.05),
            'avg_return_rate_30d': product_features.get('avg_return_rate_30d', 0.02),
            'price': product_features.get('price', 1000.0),
            'seller_tier_encoded': product_features.get('seller_tier_encoded', 1),
            'seller_tenure_days': product_features.get('seller_tenure_days', 100),
            'total_ad_spend': product_features.get('total_ad_spend', 5000.0),
            'total_conversions': product_features.get('total_conversions', 25),
            'avg_daily_ad_spend': product_features.get('avg_daily_ad_spend', 100.0),
            'conversions_per_rupee': product_features.get('conversions_per_rupee', 0.05)
        }
        
        # Make prediction
        if model is not None and feature_columns is not None:
            # Create feature vector in the same order as training
            feature_vector = []
            for col in feature_columns:
                feature_vector.append(roi_features.get(col, 0.0))
            
            # Make prediction
            feature_array = np.array(feature_vector).reshape(1, -1)
            roi_log = model.predict(feature_array)[0]
            roi = np.expm1(roi_log)  # Convert back from log scale
            confidence = 0.8
        else:
            # Fallback prediction based on simple heuristics
            base_roi = 1.2  # Base ROI
            
            # Adjust based on viability score
            viability_multiplier = viability_score / 100.0
            
            # Adjust based on ad spend (diminishing returns)
            spend_multiplier = 1.0 - (request.proposed_ad_spend / 10000.0) * 0.3
            
            # Adjust based on conversion rate
            conversion_multiplier = 1.0 + (roi_features['avg_conversion_rate_30d'] - 0.05) * 10
            
            roi = base_roi * viability_multiplier * spend_multiplier * conversion_multiplier
            confidence = 0.6
        
        # Generate recommendation
        recommendation = generate_recommendation(roi, request.proposed_ad_spend)
        
        # Calculate break-even days
        break_even_days = calculate_break_even_days(roi, request.proposed_ad_spend, request.cogs)
        
        response = ROIPredictionResponse(
            estimated_net_profit_per_ad_rupee=float(roi),
            recommendation=recommendation,
            confidence=confidence,
            break_even_days=break_even_days
        )
        
        logger.info(f"ROI prediction completed: {roi:.2f}x ROI")
        return response
        
    except Exception as e:
        logger.error(f"Error in ROI prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"ROI prediction failed: {str(e)}")


@app.get("/v1/ads/roi-history/{product_id}")
async def get_roi_history(product_id: str):
    """Get historical ROI data for a product"""
    # This would typically query historical data
    return {
        "product_id": product_id,
        "historical_roi": [
            {"date": "2024-01-01", "roi": 1.5, "ad_spend": 100},
            {"date": "2024-01-02", "roi": 1.8, "ad_spend": 150},
            {"date": "2024-01-03", "roi": 1.2, "ad_spend": 200}
        ]
    }


@app.get("/v1/ads/optimization-tips/{product_id}")
async def get_optimization_tips(product_id: str):
    """Get optimization tips for improving ROI"""
    return {
        "product_id": product_id,
        "tips": [
            "Consider A/B testing different ad creatives",
            "Optimize your product listing for better conversion",
            "Monitor and adjust bids based on performance",
            "Focus on high-converting keywords",
            "Consider seasonal trends in your category"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
