@echo off
REM Seller Intelligence Suite - Windows Setup Script
REM This script sets up the complete development environment on Windows

echo 🚀 Setting up Seller Intelligence Suite...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)
echo [SUCCESS] Docker is installed

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)
echo [SUCCESS] Docker Compose is installed

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3 first.
    exit /b 1
)
echo [SUCCESS] Python is installed

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed. Please install Node.js first.
    exit /b 1
)
echo [SUCCESS] Node.js is installed

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "models\viability_model" mkdir "models\viability_model"
if not exist "models\roi_model" mkdir "models\roi_model"
if not exist "data\processed" mkdir "data\processed"
if not exist "logs" mkdir "logs"
echo [SUCCESS] Directories created

REM Setup Python virtual environments
echo [INFO] Setting up Python virtual environments...

REM Backend services
for %%s in (viability-service roi-service) do (
    echo [INFO] Setting up %%s virtual environment...
    cd backend\%%s
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install --upgrade pip
    pip install -r requirements.txt
    call deactivate
    cd ..\..
)

REM ML models
for %%m in (viability-model roi-model) do (
    echo [INFO] Setting up %%m virtual environment...
    cd ml-models\%%m
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install --upgrade pip
    pip install -r requirements.txt
    call deactivate
    cd ..\..
)

echo [SUCCESS] Python virtual environments created

REM Setup frontend
echo [INFO] Setting up frontend...
cd frontend\seller-panel-components
call npm install
cd ..\..
echo [SUCCESS] Frontend dependencies installed

REM Generate sample data
echo [INFO] Generating sample data for testing...
cd ml-models
python -c "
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

print('Sample data generated successfully!')
"
cd ..
echo [SUCCESS] Sample data generated

REM Train initial models
echo [INFO] Training initial ML models...

REM Train viability model
echo [INFO] Training viability model...
cd ml-models\viability-model
call venv\Scripts\activate.bat
python train.py
call deactivate
cd ..\..

REM Train ROI model
echo [INFO] Training ROI model...
cd ml-models\roi-model
call venv\Scripts\activate.bat
python train.py
call deactivate
cd ..\..

echo [SUCCESS] Models trained successfully

REM Build Docker images
echo [INFO] Building Docker images...
docker build -t viability-service:latest backend\viability-service\
docker build -t roi-service:latest backend\roi-service\
echo [SUCCESS] Docker images built

REM Start services
echo [INFO] Starting services with Docker Compose...
docker-compose up -d
echo [SUCCESS] Services started

REM Wait for services to be ready
echo [INFO] Waiting for services to be ready...
timeout /t 30 /nobreak >nul

echo [SUCCESS] 🎉 Seller Intelligence Suite setup completed successfully!
echo [INFO] Services are running at:
echo [INFO]   - Viability Service: http://localhost:8001
echo [INFO]   - ROI Service: http://localhost:8002
echo [INFO]   - MLflow: http://localhost:5000
echo [INFO]   - Frontend: http://localhost:3000 (run 'npm start' in frontend\seller-panel-components)
echo.
echo [INFO] To stop services: docker-compose down
echo [INFO] To view logs: docker-compose logs -f

pause
