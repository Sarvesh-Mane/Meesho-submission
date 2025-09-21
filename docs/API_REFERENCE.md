# API Reference

## Viability Service

Base URL: `http://localhost:8001`

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "viability-service"
}
```

### Predict Viability Score
```http
POST /v1/catalog/viability-score
```

**Request Body:**
```json
{
  "title": "Amazing Wireless Headphones",
  "description": "High-quality wireless headphones with noise cancellation",
  "price": 2999.0,
  "category_id": "electronics",
  "image_urls": [
    "https://example.com/image1.jpg",
    "https://example.com/image2.jpg"
  ],
  "attributes": {
    "brand": "TechBrand",
    "color": "Black",
    "connectivity": "Bluetooth"
  },
  "seller_id": "seller123"
}
```

**Response:**
```json
{
  "viability_score": 78,
  "suggestions": [
    "Add more keywords to title",
    "Price is 10% above category average",
    "Consider adding more product images"
  ],
  "confidence": 0.85
}
```

### Get Product Features
```http
GET /v1/catalog/features/{product_id}
```

**Response:**
```json
{
  "product_id": "product123",
  "features": {
    "description_length": 150,
    "title_keyword_count": 8,
    "has_brand_name": true,
    "price_delta_from_category_mean": -0.1,
    "num_images": 4,
    "avg_image_resolution": 1920.0
  }
}
```

## ROI Service

Base URL: `http://localhost:8002`

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "roi-service"
}
```

### Predict Ad ROI
```http
POST /v1/ads/roi-prediction
```

**Request Body:**
```json
{
  "product_id": "product123",
  "cogs": 1500.0,
  "proposed_ad_spend": 200.0
}
```

**Response:**
```json
{
  "estimated_net_profit_per_ad_rupee": 1.5,
  "recommendation": "Good ROI potential. Recommended to start with a small budget and monitor performance.",
  "confidence": 0.82,
  "break_even_days": 7
}
```

### Get ROI History
```http
GET /v1/ads/roi-history/{product_id}
```

**Response:**
```json
{
  "product_id": "product123",
  "historical_roi": [
    {
      "date": "2024-01-01",
      "roi": 1.5,
      "ad_spend": 100
    },
    {
      "date": "2024-01-02",
      "roi": 1.8,
      "ad_spend": 150
    }
  ]
}
```

### Get Optimization Tips
```http
GET /v1/ads/optimization-tips/{product_id}
```

**Response:**
```json
{
  "product_id": "product123",
  "tips": [
    "Consider A/B testing different ad creatives",
    "Optimize your product listing for better conversion",
    "Monitor and adjust bids based on performance",
    "Focus on high-converting keywords",
    "Consider seasonal trends in your category"
  ]
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request data"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Prediction failed: Model not loaded"
}
```

## Rate Limiting

- Default rate limit: 100 requests per minute per IP
- Burst limit: 200 requests per minute
- Headers included in response:
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Reset`

## Authentication

Currently, the API does not require authentication. For production deployment, implement:

1. API Key authentication
2. JWT tokens
3. OAuth 2.0
4. Role-based access control

## CORS

The API supports CORS for the following origins:
- `http://localhost:3000` (Frontend development)
- `https://seller.meesho.com` (Production frontend)

## Data Models

### ViabilityPredictionRequest
```typescript
interface ViabilityPredictionRequest {
  title: string;
  description: string;
  price: number;
  category_id: string;
  image_urls: string[];
  attributes: Record<string, any>;
  seller_id: string;
}
```

### ViabilityPredictionResponse
```typescript
interface ViabilityPredictionResponse {
  viability_score: number; // 0-100
  suggestions: string[];
  confidence: number; // 0-1
}
```

### ROIPredictionRequest
```typescript
interface ROIPredictionRequest {
  product_id: string;
  cogs: number;
  proposed_ad_spend: number;
}
```

### ROIPredictionResponse
```typescript
interface ROIPredictionResponse {
  estimated_net_profit_per_ad_rupee: number;
  recommendation: string;
  confidence: number; // 0-1
  break_even_days?: number;
}
```

## SDK Examples

### Python
```python
import requests

# Viability prediction
response = requests.post(
    "http://localhost:8001/v1/catalog/viability-score",
    json={
        "title": "Test Product",
        "description": "A test product",
        "price": 100.0,
        "category_id": "electronics",
        "image_urls": ["https://example.com/image.jpg"],
        "attributes": {},
        "seller_id": "seller123"
    }
)
print(response.json())

# ROI prediction
response = requests.post(
    "http://localhost:8002/v1/ads/roi-prediction",
    json={
        "product_id": "product123",
        "cogs": 50.0,
        "proposed_ad_spend": 100.0
    }
)
print(response.json())
```

### JavaScript
```javascript
// Viability prediction
const viabilityResponse = await fetch('http://localhost:8001/v1/catalog/viability-score', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    title: 'Test Product',
    description: 'A test product',
    price: 100.0,
    category_id: 'electronics',
    image_urls: ['https://example.com/image.jpg'],
    attributes: {},
    seller_id: 'seller123'
  })
});
const viabilityData = await viabilityResponse.json();

// ROI prediction
const roiResponse = await fetch('http://localhost:8002/v1/ads/roi-prediction', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    product_id: 'product123',
    cogs: 50.0,
    proposed_ad_spend: 100.0
  })
});
const roiData = await roiResponse.json();
```

### cURL
```bash
# Viability prediction
curl -X POST "http://localhost:8001/v1/catalog/viability-score" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Product",
    "description": "A test product",
    "price": 100.0,
    "category_id": "electronics",
    "image_urls": ["https://example.com/image.jpg"],
    "attributes": {},
    "seller_id": "seller123"
  }'

# ROI prediction
curl -X POST "http://localhost:8002/v1/ads/roi-prediction" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "product123",
    "cogs": 50.0,
    "proposed_ad_spend": 100.0
  }'
```
