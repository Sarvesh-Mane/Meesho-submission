"""
ROI Model Training Script
Trains an XGBoost regressor to predict ad ROI
"""

import os
import logging
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import mlflow
import mlflow.xgboost
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import joblib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ROIModelTrainer:
    """Trainer class for the ROI prediction model"""
    
    def __init__(self, mlflow_experiment_name="roi_model"):
        self.experiment_name = mlflow_experiment_name
        self.model = None
        self.feature_columns = None
        self.target_column = "net_profit_per_ad_rupee"
        
    def setup_mlflow(self):
        """Setup MLflow experiment tracking"""
        mlflow.set_experiment(self.experiment_name)
        logger.info(f"MLflow experiment set to: {self.experiment_name}")
    
    def load_data(self, data_path: str):
        """Load processed training data"""
        logger.info(f"Loading data from {data_path}")
        
        # In production, this would load from Databricks/Spark
        # For now, we'll create synthetic data for demonstration
        np.random.seed(42)
        n_samples = 5000  # Fewer samples as not all products run ads
        
        data = {
            'viability_score': np.random.uniform(0, 100, n_samples),
            'cogs': np.random.lognormal(4, 1, n_samples),  # Cost of goods sold
            'proposed_ad_spend': np.random.lognormal(3, 1, n_samples),
            'avg_conversion_rate_30d': np.random.beta(2, 8, n_samples),
            'avg_return_rate_30d': np.random.beta(1, 9, n_samples),
            'price': np.random.lognormal(6, 1, n_samples),
            'seller_tier_encoded': np.random.choice([0, 1, 2, 3], n_samples, p=[0.4, 0.3, 0.2, 0.1]),
            'seller_tenure_days': np.random.randint(1, 1000, n_samples),
            'total_ad_spend': np.random.lognormal(5, 1, n_samples),
            'total_conversions': np.random.poisson(50, n_samples),
            'avg_daily_ad_spend': np.random.lognormal(3, 1, n_samples),
            'conversions_per_rupee': np.random.gamma(2, 0.1, n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Create target variable: net profit per ad rupee
        # This is a complex business calculation involving:
        # - Revenue from conversions
        # - Cost of goods sold
        # - Ad spend
        # - Return costs
        revenue_per_conversion = df['price'] * (1 - df['avg_return_rate_30d'])
        net_profit_per_conversion = revenue_per_conversion - df['cogs']
        
        # Calculate ROI based on ad spend efficiency
        ad_efficiency = df['conversions_per_rupee'] * df['avg_conversion_rate_30d']
        viability_multiplier = df['viability_score'] / 100
        
        df['net_profit_per_ad_rupee'] = (
            net_profit_per_conversion * ad_efficiency * viability_multiplier
        )
        
        # Add some noise and ensure positive values
        df['net_profit_per_ad_rupee'] = np.maximum(
            df['net_profit_per_ad_rupee'] + np.random.normal(0, 0.1, n_samples),
            0.1
        )
        
        logger.info(f"Loaded {len(df)} samples for ROI training")
        logger.info(f"Average ROI: {df['net_profit_per_ad_rupee'].mean():.2f}")
        return df
    
    def prepare_features(self, df):
        """Prepare features for training"""
        logger.info("Preparing features for ROI training")
        
        # Define feature columns
        self.feature_columns = [
            'viability_score',
            'cogs',
            'proposed_ad_spend',
            'avg_conversion_rate_30d',
            'avg_return_rate_30d',
            'price',
            'seller_tier_encoded',
            'seller_tenure_days',
            'total_ad_spend',
            'total_conversions',
            'avg_daily_ad_spend',
            'conversions_per_rupee'
        ]
        
        # Select features and target
        X = df[self.feature_columns]
        y = df[self.target_column]
        
        # Handle missing values
        X = X.fillna(X.median())
        
        # Log transform target for better regression performance
        y = np.log1p(y)
        
        logger.info(f"Prepared {X.shape[1]} features for ROI training")
        return X, y
    
    def train_model(self, X, y, test_size=0.2):
        """Train the XGBoost regressor"""
        logger.info("Training XGBoost regressor for ROI prediction")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # XGBoost parameters for regression
        params = {
            'objective': 'reg:squarederror',
            'eval_metric': 'rmse',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42
        }
        
        # Train model
        self.model = xgb.XGBRegressor(**params)
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            early_stopping_rounds=10,
            verbose=False
        )
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        
        # Calculate metrics (convert back from log scale)
        y_test_original = np.expm1(y_test)
        y_pred_original = np.expm1(y_pred)
        
        rmse = np.sqrt(mean_squared_error(y_test_original, y_pred_original))
        r2 = r2_score(y_test_original, y_pred_original)
        mae = mean_absolute_error(y_test_original, y_pred_original)
        
        logger.info(f"Model trained successfully")
        logger.info(f"RMSE: {rmse:.4f}")
        logger.info(f"R² Score: {r2:.4f}")
        logger.info(f"MAE: {mae:.4f}")
        
        return X_test, y_test_original, y_pred_original, rmse, r2, mae
    
    def log_model_metrics(self, X_test, y_test, y_pred, rmse, r2, mae):
        """Log model metrics to MLflow"""
        logger.info("Logging ROI model metrics to MLflow")
        
        with mlflow.start_run():
            # Log parameters
            mlflow.log_params({
                'model_type': 'XGBoost Regressor',
                'max_depth': 6,
                'learning_rate': 0.1,
                'n_estimators': 100,
                'test_size': 0.2,
                'target_transformation': 'log1p'
            })
            
            # Log metrics
            mlflow.log_metrics({
                'rmse': rmse,
                'r2_score': r2,
                'mae': mae
            })
            
            # Log feature importance
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            # Create feature importance plot
            plt.figure(figsize=(10, 6))
            sns.barplot(data=feature_importance.head(10), x='importance', y='feature')
            plt.title('Top 10 Feature Importance - ROI Model')
            plt.tight_layout()
            mlflow.log_figure(plt.gcf(), "feature_importance.png")
            plt.close()
            
            # Create prediction vs actual plot
            plt.figure(figsize=(8, 6))
            plt.scatter(y_test, y_pred, alpha=0.5)
            plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
            plt.xlabel('Actual ROI')
            plt.ylabel('Predicted ROI')
            plt.title('Predicted vs Actual ROI')
            plt.tight_layout()
            mlflow.log_figure(plt.gcf(), "prediction_plot.png")
            plt.close()
            
            # Log model
            mlflow.xgboost.log_model(
                self.model,
                "model",
                registered_model_name="roi_model"
            )
            
            logger.info("ROI model logged to MLflow successfully")
    
    def save_model(self, model_path: str):
        """Save model to disk"""
        logger.info(f"Saving ROI model to {model_path}")
        
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Save model
        joblib.dump(self.model, f"{model_path}/model.pkl")
        
        # Save feature columns
        joblib.dump(self.feature_columns, f"{model_path}/feature_columns.pkl")
        
        logger.info("ROI model saved successfully")
    
    def train_full_pipeline(self, data_path: str, model_path: str):
        """Run the complete ROI training pipeline"""
        logger.info("Starting ROI model training pipeline")
        
        try:
            # Setup MLflow
            self.setup_mlflow()
            
            # Load and prepare data
            df = self.load_data(data_path)
            X, y = self.prepare_features(df)
            
            # Train model
            X_test, y_test, y_pred, rmse, r2, mae = self.train_model(X, y)
            
            # Log to MLflow
            self.log_model_metrics(X_test, y_test, y_pred, rmse, r2, mae)
            
            # Save model
            self.save_model(model_path)
            
            logger.info("ROI model training completed successfully")
            
        except Exception as e:
            logger.error(f"Error in ROI training pipeline: {str(e)}")
            raise


def main():
    """Main function to run ROI training"""
    trainer = ROIModelTrainer()
    
    # Configuration
    data_path = os.getenv("DATA_PATH", "../../data/processed/roi_features")
    model_path = os.getenv("MODEL_PATH", "../../models/roi_model")
    
    trainer.train_full_pipeline(data_path, model_path)


if __name__ == "__main__":
    main()
