"""
Data processing pipeline for Seller Intelligence Suite
Processes raw data from Kafka streams and Data Lake to create training datasets
"""

import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.ml.feature import VectorAssembler, StringIndexer, OneHotEncoder
from pyspark.ml import Pipeline
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataProcessor:
    """Main data processing class for feature engineering"""
    
    def __init__(self, spark_session=None):
        self.spark = spark_session or self._create_spark_session()
        
    def _create_spark_session(self):
        """Create Spark session with appropriate configuration"""
        return SparkSession.builder \
            .appName("SellerIntelligenceDataPipeline") \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .getOrCreate()
    
    def load_catalog_data(self, catalog_path: str):
        """Load and process catalog data"""
        logger.info(f"Loading catalog data from {catalog_path}")
        
        catalog_df = self.spark.read.parquet(catalog_path)
        
        # Clean and standardize catalog data
        catalog_processed = catalog_df.select(
            col("product_id"),
            col("title"),
            col("description"),
            col("category_id"),
            col("price").cast("double"),
            col("image_urls"),
            col("attributes"),
            col("seller_id"),
            col("created_at").cast("timestamp")
        ).filter(
            col("product_id").isNotNull() &
            col("title").isNotNull() &
            col("price") > 0
        )
        
        return catalog_processed
    
    def load_performance_data(self, performance_path: str):
        """Load and process performance data"""
        logger.info(f"Loading performance data from {performance_path}")
        
        performance_df = self.spark.read.parquet(performance_path)
        
        # Calculate conversion and return rates
        performance_processed = performance_df.select(
            col("product_id"),
            col("date").cast("timestamp"),
            col("daily_views"),
            col("daily_clicks"),
            col("daily_sales"),
            col("daily_returns"),
            (col("daily_sales") / col("daily_clicks")).alias("conversion_rate"),
            (col("daily_returns") / col("daily_sales")).alias("return_rate")
        ).filter(
            col("daily_clicks") > 0
        )
        
        return performance_processed
    
    def load_seller_data(self, seller_path: str):
        """Load and process seller data"""
        logger.info(f"Loading seller data from {seller_path}")
        
        seller_df = self.spark.read.parquet(seller_path)
        
        seller_processed = seller_df.select(
            col("seller_id"),
            col("historical_avg_rating").cast("double"),
            col("seller_tenure_days").cast("int"),
            col("total_products").cast("int"),
            col("lifetime_sales_volume").cast("double")
        ).filter(
            col("seller_id").isNotNull()
        )
        
        return seller_processed
    
    def load_ad_data(self, ad_path: str):
        """Load and process advertising data"""
        logger.info(f"Loading ad data from {ad_path}")
        
        ad_df = self.spark.read.parquet(ad_path)
        
        ad_processed = ad_df.select(
            col("campaign_id"),
            col("product_id"),
            col("ad_spend").cast("double"),
            col("impressions").cast("int"),
            col("clicks").cast("int"),
            col("conversions").cast("int"),
            col("date").cast("timestamp")
        ).filter(
            col("ad_spend") > 0
        )
        
        return ad_processed
    
    def engineer_viability_features(self, catalog_df, performance_df, seller_df):
        """Engineer features for viability model"""
        logger.info("Engineering features for viability model")
        
        # Text-based features
        catalog_with_text_features = catalog_df.withColumn(
            "description_length", length(col("description"))
        ).withColumn(
            "title_keyword_count", size(split(col("title"), " "))
        ).withColumn(
            "has_brand_name", 
            when(col("title").rlike(r"(brand|make|model)"), 1).otherwise(0)
        )
        
        # Price-based features - calculate category mean prices
        category_avg_prices = catalog_with_text_features.groupBy("category_id") \
            .agg(avg("price").alias("category_avg_price"))
        
        catalog_with_price_features = catalog_with_text_features.join(
            category_avg_prices, "category_id", "left"
        ).withColumn(
            "price_delta_from_category_mean",
            (col("price") - col("category_avg_price")) / col("category_avg_price")
        )
        
        # Image-based features
        catalog_with_image_features = catalog_with_price_features.withColumn(
            "num_images", size(col("image_urls"))
        ).withColumn(
            "avg_image_resolution", lit(1920.0)  # Placeholder - would need actual image processing
        )
        
        # Performance-based features - 30-day rolling averages
        performance_30d = performance_df.filter(
            col("date") >= current_timestamp() - expr("INTERVAL 30 DAYS")
        ).groupBy("product_id") \
            .agg(
                avg("conversion_rate").alias("avg_conversion_rate_30d"),
                avg("return_rate").alias("avg_return_rate_30d")
            )
        
        # Seller-based features
        seller_with_tier = seller_df.withColumn(
            "seller_tier",
            when(col("lifetime_sales_volume") > 1000000, "premium")
            .when(col("lifetime_sales_volume") > 100000, "gold")
            .when(col("lifetime_sales_volume") > 10000, "silver")
            .otherwise("bronze")
        )
        
        # Join all features
        viability_features = catalog_with_image_features.join(
            performance_30d, "product_id", "left"
        ).join(
            seller_with_tier, "seller_id", "left"
        ).fillna({
            "avg_conversion_rate_30d": 0.0,
            "avg_return_rate_30d": 0.0,
            "price_delta_from_category_mean": 0.0
        })
        
        return viability_features
    
    def engineer_roi_features(self, viability_features, ad_df):
        """Engineer features for ROI model"""
        logger.info("Engineering features for ROI model")
        
        # Calculate ad performance metrics
        ad_performance = ad_df.groupBy("product_id") \
            .agg(
                sum("ad_spend").alias("total_ad_spend"),
                sum("conversions").alias("total_conversions"),
                avg("ad_spend").alias("avg_daily_ad_spend"),
                (sum("conversions") / sum("ad_spend")).alias("conversions_per_rupee")
            )
        
        # Join with viability features
        roi_features = viability_features.join(
            ad_performance, "product_id", "left"
        ).fillna({
            "total_ad_spend": 0.0,
            "total_conversions": 0,
            "avg_daily_ad_spend": 0.0,
            "conversions_per_rupee": 0.0
        })
        
        return roi_features
    
    def create_training_dataset(self, features_df, target_column, test_size=0.2):
        """Create training and test datasets"""
        logger.info(f"Creating training dataset with target: {target_column}")
        
        # Split data
        train_df, test_df = features_df.randomSplit([1-test_size, test_size], seed=42)
        
        return train_df, test_df
    
    def save_processed_data(self, df, output_path, format="parquet"):
        """Save processed data to storage"""
        logger.info(f"Saving processed data to {output_path}")
        
        if format == "parquet":
            df.write.mode("overwrite").parquet(output_path)
        elif format == "delta":
            df.write.format("delta").mode("overwrite").save(output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def run_full_pipeline(self, 
                         catalog_path: str,
                         performance_path: str,
                         seller_path: str,
                         ad_path: str,
                         output_path: str):
        """Run the complete data processing pipeline"""
        logger.info("Starting full data processing pipeline")
        
        try:
            # Load data
            catalog_df = self.load_catalog_data(catalog_path)
            performance_df = self.load_performance_data(performance_path)
            seller_df = self.load_seller_data(seller_path)
            ad_df = self.load_ad_data(ad_path)
            
            # Engineer features
            viability_features = self.engineer_viability_features(
                catalog_df, performance_df, seller_df
            )
            roi_features = self.engineer_roi_features(viability_features, ad_df)
            
            # Save processed data
            self.save_processed_data(viability_features, f"{output_path}/viability_features")
            self.save_processed_data(roi_features, f"{output_path}/roi_features")
            
            logger.info("Data processing pipeline completed successfully")
            
        except Exception as e:
            logger.error(f"Error in data processing pipeline: {str(e)}")
            raise


def main():
    """Main function to run the data pipeline"""
    processor = DataProcessor()
    
    # Configuration - these would typically come from environment variables
    catalog_path = os.getenv("CATALOG_DATA_PATH", "s3://meesho-data/catalog/")
    performance_path = os.getenv("PERFORMANCE_DATA_PATH", "s3://meesho-data/performance/")
    seller_path = os.getenv("SELLER_DATA_PATH", "s3://meesho-data/sellers/")
    ad_path = os.getenv("AD_DATA_PATH", "s3://meesho-data/ads/")
    output_path = os.getenv("OUTPUT_DATA_PATH", "s3://meesho-data/processed/")
    
    processor.run_full_pipeline(
        catalog_path=catalog_path,
        performance_path=performance_path,
        seller_path=seller_path,
        ad_path=ad_path,
        output_path=output_path
    )


if __name__ == "__main__":
    main()
