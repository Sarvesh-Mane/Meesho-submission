"""
Data schemas for the Seller Intelligence Suite
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class SellerTier(str, Enum):
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PREMIUM = "premium"


class ViabilityPredictionRequest(BaseModel):
    """Request schema for viability prediction"""
    product_id: str = Field(..., description="Unique product identifier")
    title: str = Field(..., description="Product title", min_length=1, max_length=200)
    description: str = Field(..., description="Product description", min_length=1, max_length=2000)
    price: float = Field(..., description="Product price in INR", gt=0)
    category_id: str = Field(..., description="Product category ID")
    seller_id: str = Field(..., description="Seller ID")
    image_urls: List[str] = Field(default=[], description="List of product image URLs")
    attributes: Optional[dict] = Field(default={}, description="Additional product attributes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD_12345",
                "title": "Wireless Bluetooth Headphones",
                "description": "High-quality wireless headphones with noise cancellation and 30-hour battery life",
                "price": 2999.0,
                "category_id": "ELECTRONICS_AUDIO",
                "seller_id": "SELLER_789",
                "image_urls": [
                    "https://example.com/image1.jpg",
                    "https://example.com/image2.jpg"
                ],
                "attributes": {
                    "brand": "TechBrand",
                    "color": "Black",
                    "warranty": "1 year"
                }
            }
        }


class ViabilityPredictionResponse(BaseModel):
    """Response schema for viability prediction"""
    viability_score: int = Field(..., description="Viability score (0-100)", ge=0, le=100)
    suggestions: List[str] = Field(..., description="List of improvement suggestions")
    confidence: float = Field(..., description="Prediction confidence (0-1)", ge=0, le=1)
    
    class Config:
        json_schema_extra = {
            "example": {
                "viability_score": 75,
                "suggestions": [
                    "Add more detailed product description",
                    "Upload higher quality product images",
                    "Consider optimizing product pricing"
                ],
                "confidence": 0.85
            }
        }


class ROIPredictionRequest(BaseModel):
    """Request schema for ROI prediction"""
    product_id: str = Field(..., description="Unique product identifier")
    cogs: float = Field(..., description="Cost of goods sold per unit in INR", gt=0)
    proposed_ad_spend: float = Field(..., description="Proposed daily ad spend in INR", gt=0)
    campaign_duration_days: int = Field(default=30, description="Campaign duration in days", gt=0, le=365)
    target_audience: Optional[str] = Field(default="general", description="Target audience segment")
    ad_platform: Optional[str] = Field(default="facebook", description="Advertising platform")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD_12345",
                "cogs": 1500.0,
                "proposed_ad_spend": 500.0,
                "campaign_duration_days": 30,
                "target_audience": "tech_enthusiasts",
                "ad_platform": "facebook"
            }
        }


class ROIPredictionResponse(BaseModel):
    """Response schema for ROI prediction"""
    estimated_net_profit_per_ad_rupee: float = Field(..., description="Estimated ROI (net profit per ad rupee spent)")
    recommendation: str = Field(..., description="Recommendation based on ROI prediction")
    confidence: float = Field(..., description="Prediction confidence (0-1)", ge=0, le=1)
    break_even_days: Optional[int] = Field(None, description="Estimated days to break even")
    
    class Config:
        json_schema_extra = {
            "example": {
                "estimated_net_profit_per_ad_rupee": 1.8,
                "recommendation": "Good ROI potential. Recommended to start with a small budget and monitor performance.",
                "confidence": 0.75,
                "break_even_days": 15
            }
        }


class ProductFeatures(BaseModel):
    """Schema for product features"""
    product_id: str
    description_length: int
    title_keyword_count: int
    has_brand_name: bool
    price_delta_from_category_mean: float
    num_images: int
    avg_image_resolution: float
    image_embeddings: List[float]
    avg_conversion_rate_30d: float
    avg_return_rate_30d: float
    seller_tier: SellerTier
    lifetime_sales_volume: float
    seller_tenure_days: int


class SellerFeatures(BaseModel):
    """Schema for seller features"""
    seller_id: str
    avg_conversion_rate_30d: float
    avg_return_rate_30d: float
    seller_tier: SellerTier
    lifetime_sales_volume: float
    seller_tenure_days: int
    total_products: int
    avg_product_rating: float


class AdCampaignFeatures(BaseModel):
    """Schema for ad campaign features"""
    campaign_id: str
    product_id: str
    ad_spend: float
    impressions: int
    clicks: int
    conversions: int
    ctr: float
    conversion_rate: float
    cpc: float
    cpa: float
    roi: float
    platform: str
    target_audience: str
    campaign_duration_days: int


class ModelMetrics(BaseModel):
    """Schema for model performance metrics"""
    model_name: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_roc: float
    training_date: str
    validation_date: str
    feature_importance: dict


class HealthCheckResponse(BaseModel):
    """Schema for health check response"""
    status: str
    service: str
    timestamp: Optional[str] = None
    version: Optional[str] = None