# Seller Intelligence Suite - Architecture

## Overview

The Seller Intelligence Suite is a comprehensive AI-powered platform designed to guide Meesho sellers from product upload to sustained profitability. The system consists of two core ML-powered engines working in tandem.

## System Architecture

### High-Level Components

1. **Data Sources**
   - Kafka event streams (real-time product events)
   - Databricks Data Lake (historical data)
   - BharatMLStack Feature Store (pre-computed features)

2. **ML Pipeline**
   - Feature Engineering (PySpark on Databricks)
   - Model Training (XGBoost with MLflow)
   - Model Serving (FastAPI microservices)

3. **Backend Services**
   - Viability Service (catalog viability prediction)
   - ROI Service (ad ROI optimization)

4. **Frontend**
   - React components integrated into Meesho Seller Panel

5. **Infrastructure**
   - Kubernetes orchestration
   - Redis caching
   - Monitoring and alerting

## Data Flow

```
Kafka Events + Data Lake → Feature Engineering → ML Models → FastAPI Services → React Components
```

### Detailed Data Flow

1. **Data Ingestion**
   - Raw data flows from Kafka streams and Data Lake
   - PySpark processes and cleans the data
   - Features are computed and stored in Feature Store

2. **Model Training**
   - Viability Model: Binary classification for product success
   - ROI Model: Regression for ad profitability prediction
   - Models are versioned and registered in MLflow

3. **Real-time Inference**
   - Viability Service: Predicts product success during upload
   - ROI Service: Optimizes ad spend recommendations
   - Both services use cached models and feature store

4. **Frontend Integration**
   - Real-time UI updates based on predictions
   - Interactive components for seller guidance

## Technology Stack

### Backend
- **FastAPI**: High-performance API framework
- **Redis**: Caching layer for low-latency responses
- **MLflow**: Model versioning and tracking

### ML/AI
- **PySpark**: Distributed data processing
- **XGBoost**: Gradient boosting for predictions
- **TensorFlow**: Image feature extraction
- **scikit-learn**: Additional ML utilities

### Frontend
- **React**: Component-based UI
- **TypeScript**: Type-safe development
- **Material-UI**: Consistent design system

### Infrastructure
- **Kubernetes**: Container orchestration
- **Docker**: Containerization
- **Prometheus/Grafana**: Monitoring and alerting

## Security Considerations

- API authentication and authorization
- Secure model serving
- Data privacy compliance
- Input validation and sanitization

## Scalability

- Horizontal pod autoscaling
- Redis clustering for caching
- Model versioning for zero-downtime updates
- Microservices architecture for independent scaling
