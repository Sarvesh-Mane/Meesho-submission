# Deployment Guide

## Quick Start

### Prerequisites
- Docker Desktop
- Docker Compose
- Python 3.9+
- Node.js 16+

### Windows Setup
```bash
# Run the setup script
setup.bat
```

### Linux/Mac Setup
```bash
# Make script executable and run
chmod +x setup.sh
./setup.sh
```

## Manual Setup

### 1. Environment Setup

#### Backend Services
```bash
# Viability Service
cd backend/viability-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# ROI Service
cd backend/roi-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### ML Models
```bash
# Viability Model
cd ml-models/viability-model
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# ROI Model
cd ml-models/roi-model
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Frontend
```bash
cd frontend/seller-panel-components
npm install
```

### 2. Data Preparation

```bash
# Generate sample data
cd ml-models
python -c "
import pandas as pd
import numpy as np
import os

# Generate sample data (same as in setup script)
# ... (see setup script for full code)
"
```

### 3. Model Training

```bash
# Train viability model
cd ml-models/viability-model
source venv/bin/activate
python train.py
deactivate

# Train ROI model
cd ml-models/roi-model
source venv/bin/activate
python train.py
deactivate
```

### 4. Start Services

#### Using Docker Compose (Recommended)
```bash
docker-compose up -d
```

#### Manual Start
```bash
# Start Redis
docker run -d -p 6379:6379 redis:7-alpine

# Start MLflow
docker run -d -p 5000:5000 -v mlflow_data:/mlflow python:3.9-slim sh -c "pip install mlflow && mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root /mlflow/artifacts --host 0.0.0.0 --port 5000"

# Start Viability Service
cd backend/viability-service
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8001

# Start ROI Service (in another terminal)
cd backend/roi-service
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8002

# Start Frontend (in another terminal)
cd frontend/seller-panel-components
npm start
```

## Production Deployment

### Kubernetes Deployment

1. **Apply Kubernetes manifests:**
```bash
kubectl apply -f infra/k8s/viability-service-deployment.yaml
kubectl apply -f infra/k8s/roi-service-deployment.yaml
kubectl apply -f infra/k8s/redis-deployment.yaml
```

2. **Setup monitoring:**
```bash
kubectl apply -f infra/k8s/monitoring/grafana-dashboard.yaml
kubectl apply -f infra/k8s/monitoring/prometheus-alerts.yaml
```

### Environment Variables

Create `.env` files for each service:

#### Viability Service (.env)
```
REDIS_URL=redis://redis-service:6379
MLFLOW_TRACKING_URI=http://mlflow-service:5000
MODEL_PATH=/app/models
```

#### ROI Service (.env)
```
REDIS_URL=redis://redis-service:6379
VIABILITY_SERVICE_URL=http://viability-service:80
MLFLOW_TRACKING_URI=http://mlflow-service:5000
MODEL_PATH=/app/models
```

## Monitoring

### Health Checks
- Viability Service: `GET http://localhost:8001/health`
- ROI Service: `GET http://localhost:8002/health`

### Metrics
- Prometheus metrics available at `/metrics` endpoint
- Grafana dashboards for service and business metrics
- MLflow UI for model tracking

### Logs
```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f viability-service
docker-compose logs -f roi-service
```

## Troubleshooting

### Common Issues

1. **Port conflicts:**
   - Change ports in `docker-compose.yml`
   - Update frontend API URLs

2. **Model loading errors:**
   - Ensure model files exist in correct paths
   - Check MLflow connectivity

3. **Redis connection errors:**
   - Verify Redis is running
   - Check Redis URL configuration

4. **Frontend build errors:**
   - Clear node_modules and reinstall
   - Check Node.js version compatibility

### Debug Mode

Enable debug logging by setting environment variables:
```bash
export LOG_LEVEL=DEBUG
export PYTHONPATH=/app
```

## Scaling

### Horizontal Scaling
- Use Kubernetes HPA (Horizontal Pod Autoscaler)
- Configure based on CPU/memory usage
- Set appropriate resource limits

### Performance Tuning
- Enable Redis clustering for high availability
- Use model caching strategies
- Optimize database queries
- Implement request batching

## Security

### Production Security Checklist
- [ ] Enable HTTPS/TLS
- [ ] Configure proper CORS policies
- [ ] Implement authentication/authorization
- [ ] Use secrets management
- [ ] Enable network policies
- [ ] Regular security updates
- [ ] Input validation and sanitization
- [ ] Rate limiting
