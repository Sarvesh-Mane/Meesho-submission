# Seller Intelligence Suite

An integrated, AI-powered suite within the Meesho Seller Panel that guides sellers from product upload to sustained profitability.

## 🎯 Overview

The Seller Intelligence Suite consists of two core, interconnected modules:
- **Catalog Viability Engine**: Predicts product success potential during upload
- **Profitability & Ad ROI Engine**: Optimizes advertising spend and profitability

## 🚀 Quick Start

### Windows
```bash
# Run the setup script
setup.bat
```

### Linux/Mac
```bash
# Make script executable and run
chmod +x setup.sh
./setup.sh
```

### Manual Setup
```bash
# Start services
docker-compose up -d

# Test the setup
python test_setup.py

# Start frontend (in another terminal)
cd frontend/seller-panel-components
npm start
```

## 📁 Project Structure

```
seller-intelligence-suite/
├── backend/
│   ├── viability-service/     # FastAPI service for catalog viability
│   └── roi-service/          # FastAPI service for ad ROI prediction
├── ml-models/
│   ├── viability-model/      # ML model for product viability
│   ├── roi-model/           # ML model for ad ROI prediction
│   ├── data_pipeline.py     # Data processing pipeline
│   └── image_feature_extractor.py  # Image feature extraction
├── frontend/
│   └── seller-panel-components/  # React components for seller panel
├── infra/
│   └── k8s/                  # Kubernetes deployment manifests
├── docs/                     # Documentation and architecture diagrams
├── docker-compose.yml        # Local development orchestration
├── setup.sh                  # Linux/Mac setup script
├── setup.bat                 # Windows setup script
├── test_setup.py             # Setup verification script
└── Jenkinsfile              # CI/CD pipeline
```

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.9+
- **ML/AI**: PySpark, XGBoost, MLflow, TensorFlow
- **Frontend**: React, TypeScript, Material-UI
- **Infrastructure**: Kubernetes, Docker, Redis
- **Data**: Databricks, BharatMLStack Feature Store
- **Monitoring**: Prometheus, Grafana, MLflow

## 🌐 Services

| Service | URL | Description |
|---------|-----|-------------|
| Viability Service | http://localhost:8001 | Product viability prediction |
| ROI Service | http://localhost:8002 | Ad ROI optimization |
| MLflow | http://localhost:5000 | Model tracking and registry |
| Frontend | http://localhost:3000 | Seller panel interface |

## 📊 Key Features

### Real-time Viability Prediction
- Analyzes product title, description, price, and images
- Provides viability score (0-100) and improvement suggestions
- Uses XGBoost classifier with ResNet50 image features

### Ad ROI Optimization
- Predicts return on investment for ad campaigns
- Provides recommendations and break-even analysis
- Integrates with viability scores for better predictions

### Interactive Seller Panel
- Real-time updates and responsive design
- Data visualization with charts and metrics
- Seamless integration with existing Meesho seller tools

## 🧪 Testing

```bash
# Test all services
python test_setup.py

# Test individual services
cd backend/viability-service && python -m pytest tests/ -v
cd backend/roi-service && python -m pytest tests/ -v
cd frontend/seller-panel-components && npm test
```

## 📚 Documentation

- [Architecture Overview](docs/architecture.md)
- [API Reference](docs/API_REFERENCE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Project Summary](PROJECT_SUMMARY.md)

## 🔧 Development

### Prerequisites
- Docker Desktop
- Python 3.9+
- Node.js 16+

### Environment Setup
1. Clone the repository
2. Run setup script (`setup.bat` on Windows, `setup.sh` on Linux/Mac)
3. Start services with `docker-compose up -d`
4. Access the frontend at http://localhost:3000

### API Testing
```bash
# Test viability prediction
curl -X POST "http://localhost:8001/v1/catalog/viability-score" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Product", "description": "A test product", "price": 100.0, "category_id": "electronics", "image_urls": ["https://example.com/image.jpg"], "attributes": {}, "seller_id": "seller123"}'

# Test ROI prediction
curl -X POST "http://localhost:8002/v1/ads/roi-prediction" \
  -H "Content-Type: application/json" \
  -d '{"product_id": "product123", "cogs": 50.0, "proposed_ad_spend": 100.0}'
```

## 🚀 Production Deployment

See [Deployment Guide](docs/DEPLOYMENT.md) for production deployment instructions including:
- Kubernetes deployment
- Monitoring and alerting setup
- Security configuration
- Scaling strategies

## 📈 Performance

- **Inference Latency**: < 200ms (95th percentile)
- **Throughput**: 1000+ requests/minute
- **Model Accuracy**: AUC-ROC > 0.85, R² > 0.75
- **Availability**: 99.9% uptime target

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the [documentation](docs/)
- Run `python test_setup.py` to verify setup
- Check service logs with `docker-compose logs -f`
- Open an issue on GitHub

---

**Status**: ✅ Production Ready  
**Version**: 1.0.0  
**Last Updated**: December 2024
