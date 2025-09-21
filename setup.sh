#!/bin/bash

# Seller Intelligence Suite - Setup Script
# This script sets up the complete development environment

set -e

echo "🚀 Setting up Seller Intelligence Suite..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    print_success "Docker is installed"
}

# Check if Docker Compose is installed
check_docker_compose() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    print_success "Docker Compose is installed"
}

# Check if Python is installed
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    print_success "Python 3 is installed"
}

# Check if Node.js is installed
check_node() {
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js first."
        exit 1
    fi
    print_success "Node.js is installed"
}

# Setup Python virtual environments
setup_python_envs() {
    print_status "Setting up Python virtual environments..."
    
    # Backend services
    for service in viability-service roi-service; do
        print_status "Setting up $service virtual environment..."
        cd backend/$service
        python3 -m venv venv
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
        deactivate
        cd ../..
    done
    
    # ML models
    for model in viability-model roi-model; do
        print_status "Setting up $model virtual environment..."
        cd ml-models/$model
        python3 -m venv venv
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
        deactivate
        cd ../..
    done
    
    print_success "Python virtual environments created"
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    cd frontend/seller-panel-components
    npm install
    cd ../..
    print_success "Frontend dependencies installed"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    mkdir -p models/viability_model
    mkdir -p models/roi_model
    mkdir -p data/processed
    mkdir -p logs
    print_success "Directories created"
}

# Generate sample data for testing
generate_sample_data() {
    print_status "Generating sample data for testing..."
    cd ml-models
    
    # Create a simple script to generate sample data
    cat > generate_sample_data.py << 'EOF'
import pandas as pd
import numpy as np
import os

# Set random seed for reproducibility
np.random.seed(42)

# Generate sample viability data
n_samples = 1000
viability_data = {
    'product_id': [f'product_{i:04d}' for i in range(n_samples)],
    'description_length': np.random.randint(50, 500, n_samples),
    'title_keyword_count': np.random.randint(3, 15, n_samples),
    'has_brand_name': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
    'price_delta_from_category_mean': np.random.normal(0, 0.3, n_samples),
    'num_images': np.random.randint(1, 10, n_samples),
    'avg_image_resolution': np.random.uniform(800, 1920, n_samples),
    'avg_conversion_rate_30d': np.random.beta(2, 8, n_samples),
    'avg_return_rate_30d': np.random.beta(1, 9, n_samples),
    'seller_tier_encoded': np.random.choice([0, 1, 2, 3], n_samples, p=[0.4, 0.3, 0.2, 0.1]),
    'lifetime_sales_volume': np.random.lognormal(8, 2, n_samples),
    'seller_tenure_days': np.random.randint(1, 1000, n_samples),
    'price': np.random.lognormal(6, 1, n_samples)
}

# Create target variable
viability_score = (
    viability_data['avg_conversion_rate_30d'] * 0.3 +
    (1 - viability_data['avg_return_rate_30d']) * 0.2 +
    (viability_data['seller_tier_encoded'] / 3) * 0.2 +
    (viability_data['num_images'] / 10) * 0.1 +
    (1 - np.abs(viability_data['price_delta_from_category_mean'])) * 0.2
)
viability_data['is_viable'] = (viability_score > 0.5).astype(int)

# Save viability data
viability_df = pd.DataFrame(viability_data)
os.makedirs('../data/processed', exist_ok=True)
viability_df.to_parquet('../data/processed/viability_features.parquet', index=False)

# Generate sample ROI data
n_roi_samples = 500
roi_data = {
    'product_id': [f'product_{i:04d}' for i in range(n_roi_samples)],
    'viability_score': np.random.uniform(30, 90, n_roi_samples),
    'cogs': np.random.lognormal(4, 1, n_roi_samples),
    'proposed_ad_spend': np.random.lognormal(3, 1, n_roi_samples),
    'avg_conversion_rate_30d': np.random.beta(2, 8, n_roi_samples),
    'avg_return_rate_30d': np.random.beta(1, 9, n_roi_samples),
    'price': np.random.lognormal(6, 1, n_roi_samples),
    'seller_tier_encoded': np.random.choice([0, 1, 2, 3], n_roi_samples, p=[0.4, 0.3, 0.2, 0.1]),
    'seller_tenure_days': np.random.randint(1, 1000, n_roi_samples),
    'total_ad_spend': np.random.lognormal(5, 1, n_roi_samples),
    'total_conversions': np.random.poisson(50, n_roi_samples),
    'avg_daily_ad_spend': np.random.lognormal(3, 1, n_roi_samples),
    'conversions_per_rupee': np.random.gamma(2, 0.1, n_roi_samples)
}

# Create ROI target
revenue_per_conversion = roi_data['price'] * (1 - roi_data['avg_return_rate_30d'])
net_profit_per_conversion = revenue_per_conversion - roi_data['cogs']
ad_efficiency = roi_data['conversions_per_rupee'] * roi_data['avg_conversion_rate_30d']
viability_multiplier = roi_data['viability_score'] / 100

roi_data['net_profit_per_ad_rupee'] = (
    net_profit_per_conversion * ad_efficiency * viability_multiplier
)
roi_data['net_profit_per_ad_rupee'] = np.maximum(
    roi_data['net_profit_per_ad_rupee'] + np.random.normal(0, 0.1, n_roi_samples),
    0.1
)

# Save ROI data
roi_df = pd.DataFrame(roi_data)
roi_df.to_parquet('../data/processed/roi_features.parquet', index=False)

print("Sample data generated successfully!")
EOF

    python3 generate_sample_data.py
    rm generate_sample_data.py
    cd ..
    print_success "Sample data generated"
}

# Train initial models
train_models() {
    print_status "Training initial ML models..."
    
    # Train viability model
    print_status "Training viability model..."
    cd ml-models/viability-model
    source venv/bin/activate
    python train.py
    deactivate
    cd ../..
    
    # Train ROI model
    print_status "Training ROI model..."
    cd ml-models/roi-model
    source venv/bin/activate
    python train.py
    deactivate
    cd ../..
    
    print_success "Models trained successfully"
}

# Build Docker images
build_docker_images() {
    print_status "Building Docker images..."
    
    # Build backend services
    docker build -t viability-service:latest backend/viability-service/
    docker build -t roi-service:latest backend/roi-service/
    
    # Build ML model images
    docker build -t viability-model:latest ml-models/viability-model/
    docker build -t roi-model:latest ml-models/roi-model/
    
    print_success "Docker images built"
}

# Start services
start_services() {
    print_status "Starting services with Docker Compose..."
    docker-compose up -d
    print_success "Services started"
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for viability service
    print_status "Waiting for viability service..."
    timeout=60
    while [ $timeout -gt 0 ]; do
        if curl -s http://localhost:8001/health > /dev/null 2>&1; then
            print_success "Viability service is ready"
            break
        fi
        sleep 2
        timeout=$((timeout - 2))
    done
    
    # Wait for ROI service
    print_status "Waiting for ROI service..."
    timeout=60
    while [ $timeout -gt 0 ]; do
        if curl -s http://localhost:8002/health > /dev/null 2>&1; then
            print_success "ROI service is ready"
            break
        fi
        sleep 2
        timeout=$((timeout - 2))
    done
    
    # Wait for MLflow
    print_status "Waiting for MLflow..."
    timeout=60
    while [ $timeout -gt 0 ]; do
        if curl -s http://localhost:5000 > /dev/null 2>&1; then
            print_success "MLflow is ready"
            break
        fi
        sleep 2
        timeout=$((timeout - 2))
    done
}

# Run tests
run_tests() {
    print_status "Running tests..."
    
    # Test backend services
    cd backend/viability-service
    source venv/bin/activate
    python -m pytest tests/ -v
    deactivate
    cd ../..
    
    cd backend/roi-service
    source venv/bin/activate
    python -m pytest tests/ -v
    deactivate
    cd ../..
    
    print_success "Tests completed"
}

# Main setup function
main() {
    print_status "Starting Seller Intelligence Suite setup..."
    
    # Check prerequisites
    check_docker
    check_docker_compose
    check_python
    check_node
    
    # Setup environment
    create_directories
    setup_python_envs
    setup_frontend
    generate_sample_data
    train_models
    build_docker_images
    start_services
    wait_for_services
    run_tests
    
    print_success "🎉 Seller Intelligence Suite setup completed successfully!"
    print_status "Services are running at:"
    print_status "  - Viability Service: http://localhost:8001"
    print_status "  - ROI Service: http://localhost:8002"
    print_status "  - MLflow: http://localhost:5000"
    print_status "  - Frontend: http://localhost:3000 (run 'npm start' in frontend/seller-panel-components)"
    print_status ""
    print_status "To stop services: docker-compose down"
    print_status "To view logs: docker-compose logs -f"
}

# Run main function
main "$@"
