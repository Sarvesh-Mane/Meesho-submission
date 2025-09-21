"""
Image Feature Extractor for catalog viability prediction
"""

import os
import logging
import requests
import numpy as np
from typing import List, Dict, Any, Optional
from PIL import Image
import io
import tensorflow as tf
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import preprocess_input
from tensorflow.keras.preprocessing import image

logger = logging.getLogger(__name__)


class ImageFeatureExtractor:
    """Extract features from product images using ResNet50"""
    
    def __init__(self):
        """Initialize the image feature extractor"""
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the ResNet50 model for feature extraction"""
        try:
            # Load ResNet50 without the top classification layer
            self.model = ResNet50(
                weights='imagenet',
                include_top=False,
                pooling='avg',
                input_shape=(224, 224, 3)
            )
            logger.info("ResNet50 model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading ResNet50 model: {str(e)}")
            self.model = None
    
    def _download_image(self, url: str) -> Optional[Image.Image]:
        """Download image from URL"""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Open image from bytes
            img = Image.open(io.BytesIO(response.content))
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            return img
        except Exception as e:
            logger.warning(f"Error downloading image from {url}: {str(e)}")
            return None
    
    def _preprocess_image(self, img: Image.Image) -> np.ndarray:
        """Preprocess image for ResNet50"""
        try:
            # Resize to 224x224
            img = img.resize((224, 224))
            
            # Convert to numpy array
            img_array = image.img_to_array(img)
            
            # Expand dimensions for batch processing
            img_array = np.expand_dims(img_array, axis=0)
            
            # Preprocess for ResNet50
            img_array = preprocess_input(img_array)
            
            return img_array
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            return None
    
    def extract_features(self, image_url: str) -> Optional[np.ndarray]:
        """Extract features from a single image"""
        if self.model is None:
            logger.warning("Model not loaded, returning zero features")
            return np.zeros(2048)  # ResNet50 feature vector size
        
        try:
            # Download image
            img = self._download_image(image_url)
            if img is None:
                return np.zeros(2048)
            
            # Preprocess image
            img_array = self._preprocess_image(img)
            if img_array is None:
                return np.zeros(2048)
            
            # Extract features
            features = self.model.predict(img_array, verbose=0)
            
            return features.flatten()
        except Exception as e:
            logger.error(f"Error extracting features from {image_url}: {str(e)}")
            return np.zeros(2048)
    
    def get_average_features(self, image_urls: List[str]) -> np.ndarray:
        """Get average features from multiple images"""
        if not image_urls:
            return np.zeros(2048)
        
        features_list = []
        for url in image_urls:
            features = self.extract_features(url)
            if features is not None:
                features_list.append(features)
        
        if not features_list:
            return np.zeros(2048)
        
        # Return average features
        return np.mean(features_list, axis=0)
    
    def get_image_metadata(self, image_url: str) -> Dict[str, Any]:
        """Get basic metadata about an image"""
        try:
            img = self._download_image(image_url)
            if img is None:
                return {'width': 0, 'height': 0, 'format': 'unknown'}
            
            return {
                'width': img.width,
                'height': img.height,
                'format': img.format,
                'mode': img.mode
            }
        except Exception as e:
            logger.warning(f"Error getting metadata for {image_url}: {str(e)}")
            return {'width': 0, 'height': 0, 'format': 'unknown'}
    
    def get_image_quality_score(self, image_url: str) -> float:
        """Get a quality score for an image (0-1)"""
        try:
            img = self._download_image(image_url)
            if img is None:
                return 0.0
            
            # Simple quality metrics
            width, height = img.size
            
            # Resolution score (higher is better)
            resolution_score = min(width * height / (1920 * 1080), 1.0)
            
            # Aspect ratio score (closer to 1:1 is better for product images)
            aspect_ratio = max(width, height) / min(width, height)
            aspect_score = 1.0 - min(abs(aspect_ratio - 1.0) / 2.0, 1.0)
            
            # Size score (not too small, not too large)
            size_score = 1.0 if 400 <= min(width, height) <= 2000 else 0.5
            
            # Overall quality score
            quality_score = (resolution_score + aspect_score + size_score) / 3.0
            
            return min(max(quality_score, 0.0), 1.0)
        except Exception as e:
            logger.warning(f"Error calculating quality score for {image_url}: {str(e)}")
            return 0.0
    
    def get_dominant_colors(self, image_url: str, num_colors: int = 5) -> List[tuple]:
        """Get dominant colors in an image"""
        try:
            img = self._download_image(image_url)
            if img is None:
                return [(0, 0, 0)] * num_colors
            
            # Resize for faster processing
            img = img.resize((150, 150))
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Reshape to list of pixels
            pixels = img_array.reshape(-1, 3)
            
            # Use K-means to find dominant colors
            from sklearn.cluster import KMeans
            
            kmeans = KMeans(n_clusters=num_colors, random_state=42, n_init=10)
            kmeans.fit(pixels)
            
            # Get cluster centers (dominant colors)
            colors = kmeans.cluster_centers_.astype(int)
            
            return [tuple(color) for color in colors]
        except Exception as e:
            logger.warning(f"Error extracting dominant colors from {image_url}: {str(e)}")
            return [(0, 0, 0)] * num_colors
    
    def batch_extract_features(self, image_urls: List[str], batch_size: int = 4) -> List[np.ndarray]:
        """Extract features from multiple images in batches"""
        if not image_urls:
            return []
        
        features_list = []
        
        for i in range(0, len(image_urls), batch_size):
            batch_urls = image_urls[i:i + batch_size]
            batch_features = []
            
            for url in batch_urls:
                features = self.extract_features(url)
                batch_features.append(features)
            
            features_list.extend(batch_features)
        
        return features_list