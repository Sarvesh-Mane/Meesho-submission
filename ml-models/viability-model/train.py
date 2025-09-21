"""
Viability Model Training Script
Trains an XGBoost classifier to predict product viability
"""

import os
import logging
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, f1_score, classification_report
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


class ViabilityModelTrainer:
    """Trainer class for the viability prediction model"""
    
    def __init__(self, mlflow_experiment_name="viability_model"):
        self.experiment_name = mlflow_experiment_name
        self.model = None
        self.feature_columns = None
        self.target_column = "is_viable"
        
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
        n_samples = 10000
        
        data = {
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
        
        df = pd.DataFrame(data)
        
        # Create target variable based on business logic
        # Product is viable if it has good conversion rate, reasonable price, and seller experience
        viability_score = (
            df['avg_conversion_rate_30d'] * 0.3 +
            (1 - df['avg_return_rate_30d']) * 0.2 +
            (df['seller_tier_encoded'] / 3) * 0.2 +
            (df['num_images'] / 10) * 0.1 +
            (1 - abs(df['price_delta_from_category_mean'])) * 0.2
        )
        
        df['is_viable'] = (viability_score > 0.5).astype(int)
        
        logger.info(f"Loaded {len(df)} samples with {df['is_viable'].sum()} viable products")
        return df
    
    def prepare_features(self, df):
        """Prepare features for training"""
        logger.info("Preparing features for training")
        
        # Define feature columns
        self.feature_columns = [
            'description_length',
            'title_keyword_count', 
            'has_brand_name',
            'price_delta_from_category_mean',
            'num_images',
            'avg_image_resolution',
            'avg_conversion_rate_30d',
            'avg_return_rate_30d',
            'seller_tier_encoded',
            'lifetime_sales_volume',
            'seller_tenure_days',
            'price'
        ]
        
        # Select features and target
        X = df[self.feature_columns]
        y = df[self.target_column]
        
        # Handle missing values
        X = X.fillna(X.median())
        
        logger.info(f"Prepared {X.shape[1]} features for training")
        return X, y
    
    def train_model(self, X, y, test_size=0.2):
        """Train the XGBoost model"""
        logger.info("Training XGBoost model")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # XGBoost parameters
        params = {
            'objective': 'binary:logistic',
            'eval_metric': 'auc',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42
        }
        
        # Train model
        self.model = xgb.XGBClassifier(**params)
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            early_stopping_rounds=10,
            verbose=False
        )
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        auc_score = roc_auc_score(y_test, y_pred_proba)
        f1 = f1_score(y_test, y_pred)
        
        logger.info(f"Model trained successfully")
        logger.info(f"AUC Score: {auc_score:.4f}")
        logger.info(f"F1 Score: {f1:.4f}")
        
        return X_test, y_test, y_pred, y_pred_proba, auc_score, f1
    
    def log_model_metrics(self, X_test, y_test, y_pred, y_pred_proba, auc_score, f1):
        """Log model metrics to MLflow"""
        logger.info("Logging metrics to MLflow")
        
        with mlflow.start_run():
            # Log parameters
            mlflow.log_params({
                'model_type': 'XGBoost',
                'max_depth': 6,
                'learning_rate': 0.1,
                'n_estimators': 100,
                'test_size': 0.2
            })
            
            # Log metrics
            mlflow.log_metrics({
                'auc_score': auc_score,
                'f1_score': f1,
                'accuracy': (y_pred == y_test).mean()
            })
            
            # Log feature importance
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            # Create feature importance plot
            plt.figure(figsize=(10, 6))
            sns.barplot(data=feature_importance.head(10), x='importance', y='feature')
            plt.title('Top 10 Feature Importance')
            plt.tight_layout()
            mlflow.log_figure(plt.gcf(), "feature_importance.png")
            plt.close()
            
            # Log classification report
            report = classification_report(y_test, y_pred, output_dict=True)
            mlflow.log_dict(report, "classification_report.json")
            
            # Log model
            mlflow.xgboost.log_model(
                self.model,
                "model",
                registered_model_name="viability_model"
            )
            
            logger.info("Model logged to MLflow successfully")
    
    def save_model(self, model_path: str):
        """Save model to disk"""
        logger.info(f"Saving model to {model_path}")
        
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Save model
        joblib.dump(self.model, f"{model_path}/model.pkl")
        
        # Save feature columns
        joblib.dump(self.feature_columns, f"{model_path}/feature_columns.pkl")
        
        logger.info("Model saved successfully")
    
    def train_full_pipeline(self, data_path: str, model_path: str):
        """Run the complete training pipeline"""
        logger.info("Starting viability model training pipeline")
        
        try:
            # Setup MLflow
            self.setup_mlflow()
            
            # Load and prepare data
            df = self.load_data(data_path)
            X, y = self.prepare_features(df)
            
            # Train model
            X_test, y_test, y_pred, y_pred_proba, auc_score, f1 = self.train_model(X, y)
            
            # Log to MLflow
            self.log_model_metrics(X_test, y_test, y_pred, y_pred_proba, auc_score, f1)
            
            # Save model
            self.save_model(model_path)
            
            logger.info("Viability model training completed successfully")
            
        except Exception as e:
            logger.error(f"Error in training pipeline: {str(e)}")
            raise


def main():
    """Main function to run training"""
    trainer = ViabilityModelTrainer()
    
    # Configuration
    data_path = os.getenv("DATA_PATH", "../../data/processed/viability_features")
    model_path = os.getenv("MODEL_PATH", "../../models/viability_model")
    
    trainer.train_full_pipeline(data_path, model_path)


if __name__ == "__main__":
    main()
