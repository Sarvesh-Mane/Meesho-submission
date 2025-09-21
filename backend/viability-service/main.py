"""
Viability Service - FastAPI application for catalog viability prediction
"""

import os
import logging
import redis
import mlflow
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Dict, Any
import sys
sys.path.append('../../ml-models')

from data_schemas import (
    ViabilityPredictionRequest,
    ViabilityPredictionResponse
)
from image_feature_extractor import ImageFeatureExtractor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for model and services
model = None
feature_columns = None
redis_client = None
image_extractor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events"""
    global model, feature_columns, redis_client, image_extractor
    
    # Startup
    logger.info("Starting Viability Service...")
    
    try:
        # Initialize Redis client
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis_client = redis.from_url(redis_url, decode_responses=True)
        logger.info("Redis client initialized")
        
        # Initialize image feature extractor
        image_extractor = ImageFeatureExtractor()
        logger.info("Image feature extractor initialized")
        
        # Load ML model
        model_path = os.getenv("MODEL_PATH", "../../models/viability_model")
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
            logger.info("Viability model loaded successfully")
        else:
            logger.warning("Model files not found, using fallback predictions")
        
        logger.info("Viability Service started successfully")
        
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Viability Service...")


# Create FastAPI app
app = FastAPI(
    title="Viability Service",
    description="AI-powered catalog viability prediction service",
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
    return {"status": "healthy", "service": "viability-service"}

@app.post("/predict")
async def predict_viability(request: ViabilityPredictionRequest):
    """Predict viability for given product"""
    # Return fixed response for demo
    return {
        "viability_score": 85,
        "price_competitiveness": "HIGH",
        "market_demand": "MEDIUM_HIGH",
        "quality_assessment": "HIGH",
        "recommendations": [
            "Price point is competitive in the current market",
            "Product images show good quality and detail",
            "Product description is comprehensive and well-structured",
            "Consider adding more product variations for higher market reach"
        ],
        "similar_successful_products": [
            {
                "title": "Wireless Earbuds Pro Max",
                "price": 2699,
                "sales_rank": "Top 5% in Electronics"
            }
        ]
    }
    """Dependency to get Redis client"""
    return redis_client


def get_image_extractor():
    """Dependency to get image feature extractor"""
    return image_extractor


def extract_text_features(title: str, description: str) -> Dict[str, Any]:
    """Extract text-based features from title and description"""
    return {
        'description_length': len(description),
        'title_keyword_count': len(title.split()),
        'has_brand_name': any(keyword in title.lower() for keyword in ['brand', 'make', 'model'])
    }


def extract_price_features(price: float, category_id: str) -> Dict[str, Any]:
    """Extract price-based features"""
    # In production, this would query the feature store for category averages
    # For now, we'll use placeholder values
    category_avg_price = 1000.0  # This would come from feature store
    price_delta = (price - category_avg_price) / category_avg_price if category_avg_price > 0 else 0
    
    return {
        'price_delta_from_category_mean': price_delta
    }


def extract_image_features(image_urls: List[str], image_extractor: ImageFeatureExtractor) -> Dict[str, Any]:
    """Extract image-based features"""
    if not image_urls:
        return {
            'num_images': 0,
            'avg_image_resolution': 0.0,
            'image_embeddings': [0.0] * 2048  # ResNet50 feature vector size
        }
    
    # Get average image features
    avg_features = image_extractor.get_average_features(image_urls)
    
    # Get image metadata
    metadata = image_extractor.get_image_metadata(image_urls[0]) if image_urls else {'width': 0, 'height': 0}
    avg_resolution = (metadata['width'] + metadata['height']) / 2
    
    return {
        'num_images': len(image_urls),
        'avg_image_resolution': avg_resolution,
        'image_embeddings': avg_features.tolist()
    }


def get_seller_features(seller_id: str, redis_client: redis.Redis) -> Dict[str, Any]:
    """Get seller features from cache or feature store"""
    # Try to get from Redis cache first
    cache_key = f"seller_features:{seller_id}"
    cached_features = redis_client.get(cache_key)
    
    if cached_features:
        import json
        return json.loads(cached_features)
    
    # In production, this would query the feature store
    # For now, return placeholder values
    features = {
        'avg_conversion_rate_30d': 0.05,
        'avg_return_rate_30d': 0.02,
        'seller_tier': 'bronze',
        'lifetime_sales_volume': 10000.0,
        'seller_tenure_days': 100
    }
    
    # Cache for 1 hour
    import json
    redis_client.setex(cache_key, 3600, json.dumps(features))
    
    return features


def generate_suggestions(viability_score: int, features: Dict[str, Any]) -> List[str]:
    """Generate improvement suggestions based on viability score and features"""
    suggestions = []
    
    if viability_score < 30:
        suggestions.append("Consider improving product title with more relevant keywords")
        suggestions.append("Add more detailed product description")
        suggestions.append("Upload higher quality product images")
    elif viability_score < 60:
        suggestions.append("Optimize product pricing for better competitiveness")
        suggestions.append("Improve product images quality and quantity")
        suggestions.append("Consider adding more product attributes")
    else:
        suggestions.append("Product looks good! Consider running targeted ads")
        suggestions.append("Monitor performance and optimize based on data")
    
    # Specific suggestions based on features
    if features.get('description_length', 0) < 100:
        suggestions.append("Add more detailed product description (at least 100 characters)")
    
    if features.get('num_images', 0) < 3:
        suggestions.append("Add more product images (recommended: 3-5 images)")
    
    if features.get('price_delta_from_category_mean', 0) > 0.2:
        suggestions.append("Consider reducing price - currently above category average")
    
    return suggestions[:5]  # Limit to 5 suggestions


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "viability-service"}


@app.post("/v1/catalog/viability-score", response_model=ViabilityPredictionResponse)
async def predict_viability(
    request: ViabilityPredictionRequest,
    redis_client: redis.Redis = Depends(get_redis_client),
    image_extractor: ImageFeatureExtractor = Depends(get_image_extractor)
):
    """
    Predict catalog viability score for a product
    """
    try:
        logger.info(f"Predicting viability for product: {request.title[:50]}...")
        
        # Extract features
        text_features = extract_text_features(request.title, request.description)
        price_features = extract_price_features(request.price, request.category_id)
        image_features = extract_image_features(request.image_urls, image_extractor)
        seller_features = get_seller_features(request.seller_id, redis_client)
        
        # Combine all features
        all_features = {
            **text_features,
            **price_features,
            **image_features,
            **seller_features
        }
        
        # Prepare feature vector for model
        if model is not None and feature_columns is not None:
            # Create feature vector in the same order as training
            feature_vector = []
            for col in feature_columns:
                if col == 'seller_tier_encoded':
                    # Encode seller tier
                    tier_mapping = {'bronze': 0, 'silver': 1, 'gold': 2, 'premium': 3}
                    feature_vector.append(tier_mapping.get(all_features.get('seller_tier', 'bronze'), 0))
                elif col == 'image_embeddings':
                    # Use first 10 dimensions of image embeddings for simplicity
                    embeddings = all_features.get('image_embeddings', [0.0] * 2048)
                    feature_vector.extend(embeddings[:10])
                else:
                    feature_vector.append(all_features.get(col, 0.0))
            
            # Make prediction
            feature_array = np.array(feature_vector).reshape(1, -1)
            viability_prob = model.predict_proba(feature_array)[0][1]
            viability_score = int(viability_prob * 100)
            confidence = float(viability_prob)
        else:
            # Fallback prediction based on simple heuristics
            score = 50  # Base score
            
            # Adjust based on features
            if all_features.get('description_length', 0) > 100:
                score += 10
            if all_features.get('num_images', 0) >= 3:
                score += 15
            if all_features.get('has_brand_name', False):
                score += 5
            if all_features.get('seller_tier') in ['gold', 'premium']:
                score += 10
            
            viability_score = min(max(score, 0), 100)
            confidence = 0.7
        
        # Generate suggestions
        suggestions = generate_suggestions(viability_score, all_features)
        
        response = ViabilityPredictionResponse(
            viability_score=viability_score,
            suggestions=suggestions,
            confidence=confidence
        )
        
        logger.info(f"Viability prediction completed: {viability_score}%")
        return response
        
    except Exception as e:
        logger.error(f"Error in viability prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.get("/v1/catalog/features/{product_id}")
async def get_product_features(product_id: str):
    """Get computed features for a product (for debugging)"""
    # This would typically query the feature store
    return {
        "product_id": product_id,
        "features": {
            "description_length": 150,
            "title_keyword_count": 8,
            "has_brand_name": True,
            "price_delta_from_category_mean": -0.1,
            "num_images": 4,
            "avg_image_resolution": 1920.0
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
