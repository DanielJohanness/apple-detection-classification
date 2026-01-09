"""
================================================================================
APPLE CLASSIFIER MODULE - CNN CLASSIFICATION
================================================================================
Module untuk mengklasifikasikan apel sebagai Fresh (Segar) atau Rotten (Busuk)

Menggunakan:
- MobileNetV2 dengan Transfer Learning
- Model terlatih: FreshApple_model.h5
- Binary classification (Fresh vs Rotten)

Output:
- Class: 'fresh' atau 'rotten'
- Confidence score (0-1)
================================================================================
"""

import numpy as np
import os
import cv2
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image as keras_image
from typing import Dict, Union
import tensorflow as tf

class AppleClassifier:
    """
    Classifier untuk mengklasifikasikan apel sebagai Fresh atau Rotten
    menggunakan CNN (MobileNetV2 dengan Transfer Learning)
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize classifier dengan trained model
        
        Args:
            model_path: Path ke model .h5 file
                       Jika None, akan mencari di models/FreshApple_model.h5
        """
        print("Initializing Apple Classifier...")
        
        # Default model path
        if model_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(script_dir, '..'))
            model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')
        
        self.model_path = model_path
        
        # Verify model exists
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model tidak ditemukan: {model_path}")
        
        try:
            print(f"[LOADING] Loading model dari: {model_path}")
            self.model = load_model(model_path)
            print("[SUCCESS] Model berhasil di-load!")
            
        except Exception as e:
            print(f"[ERROR] Error loading model: {e}")
            raise RuntimeError(f"Gagal load model: {e}")
    
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image untuk input ke CNN classifier
        
        Args:
            image: Input image (numpy array, RGB format)
        
        Returns:
            Preprocessed array siap untuk prediction (shape: 1, 224, 224, 3)
        """
        # Ensure image is RGB
        if len(image.shape) == 2:  # Grayscale
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:  # RGBA
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
        
        # Resize to 224x224 (MobileNetV2 input size)
        if image.shape[:2] != (224, 224):
            image = cv2.resize(image, (224, 224))
        
        # Normalize to [0, 1]
        image = image.astype(np.float32) / 255.0
        
        # Add batch dimension
        image = np.expand_dims(image, axis=0)
        
        return image
    
    def classify(self, image_crop: np.ndarray) -> Dict[str, Union[str, float]]:
        """
        Classify apel crop sebagai Fresh atau Rotten
        
        Args:
            image_crop: Cropped image dari detected region (numpy array, RGB)
        
        Returns:
            Dictionary containing:
            - 'class': 'fresh' atau 'rotten'
            - 'confidence': float (0-1), confidence untuk predicted class
            - 'raw_prediction': float (0-1), raw output dari model
                               (0 = Rotten, 1 = Fresh)
        """
        # Preprocess image
        preprocessed = self.preprocess(image_crop)
        
        # Run prediction
        prediction = self.model.predict(preprocessed, verbose=0)
        raw_pred = float(prediction[0][0])
        
        # Interpret prediction
        # Model output: sigmoid activation
        # Class indices (alphabetical): FreshApple=0, RottenApple=1
        # 0.0 - 0.5 = Fresh (class 0)
        # 0.5 - 1.0 = Rotten (class 1)
        if raw_pred > 0.5:
            predicted_class = 'rotten'
            confidence = raw_pred  # Confidence untuk Rotten
        else:
            predicted_class = 'fresh'
            confidence = 1.0 - raw_pred  # Confidence untuk Fresh
        
        result = {
            'class': predicted_class,
            'confidence': confidence,
            'raw_prediction': raw_pred
        }
        
        return result
    
    def classify_batch(self, image_crops: list) -> list:
        """
        Classify multiple image crops sekaligus (batch processing)
        
        Args:
            image_crops: List of cropped images (numpy arrays, RGB)
        
        Returns:
            List of classification results (same format as classify())
        """
        if len(image_crops) == 0:
            return []
        
        # Preprocess all images
        preprocessed_batch = np.vstack([self.preprocess(crop) for crop in image_crops])
        
        # Run batch prediction
        predictions = self.model.predict(preprocessed_batch, verbose=0)
        
        # Process results
        results = []
        for pred in predictions:
            raw_pred = float(pred[0])
            
            if raw_pred > 0.5:
                predicted_class = 'rotten'
                confidence = raw_pred
            else:
                predicted_class = 'fresh'
                confidence = 1.0 - raw_pred
            
            result = {
                'class': predicted_class,
                'confidence': confidence,
                'raw_prediction': raw_pred
            }
            results.append(result)
        
        return results


# Test function
def test_classifier():
    """
    Test function untuk verify classifier works
    """
    import os
    
    print("\n" + "="*70)
    print("TEST APPLE CLASSIFIER")
    print("="*70)
    
    # Initialize classifier
    classifier = AppleClassifier()
    
    # Find sample images
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))
    
    # Test dengan fresh apple
    fresh_paths = [
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).jpg'),
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).png'),
        os.path.join(project_root, 'dataset_split', 'test', 'FreshApple', 'freshApple (811).png'),
    ]
    
    # Test dengan rotten apple
    rotten_paths = [
        os.path.join(project_root, 'dataset', 'RottenApple', 'rottenApple (1).jpg'),
        os.path.join(project_root, 'dataset', 'RottenApple', 'rottenApple (1).png'),
        os.path.join(project_root, 'dataset_split', 'test', 'RottenApple', 'rottenApple (7).jpg'),
    ]
    
    # Find fresh image
    fresh_path = None
    for path in fresh_paths:
        if os.path.exists(path):
            fresh_path = path
            break
    
    # Find rotten image
    rotten_path = None
    for path in rotten_paths:
        if os.path.exists(path):
            rotten_path = path
            break
    
    if fresh_path is None and rotten_path is None:
        print("[ERROR] Sample images tidak ditemukan")
        return
    
    # Test Fresh Apple
    if fresh_path:
        print(f"\n📷 Testing Fresh Apple: {os.path.basename(fresh_path)}")
        image = cv2.imread(fresh_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        print(f"   Image shape: {image_rgb.shape}")
        
        result = classifier.classify(image_rgb)
        print(f"\n   Result:")
        print(f"   - Class: {result['class'].upper()}")
        print(f"   - Confidence: {result['confidence']:.4f} ({result['confidence']*100:.2f}%)")
        print(f"   - Raw prediction: {result['raw_prediction']:.4f}")
        
        if result['class'] == 'fresh':
            print("   [OK] Correct classification!")
        else:
            print("   [ERROR] Incorrect classification!")
    
    # Test Rotten Apple
    if rotten_path:
        print(f"\n📷 Testing Rotten Apple: {os.path.basename(rotten_path)}")
        image = cv2.imread(rotten_path)
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        print(f"   Image shape: {image_rgb.shape}")
        
        result = classifier.classify(image_rgb)
        print(f"\n   Result:")
        print(f"   - Class: {result['class'].upper()}")
        print(f"   - Confidence: {result['confidence']:.4f} ({result['confidence']*100:.2f}%)")
        print(f"   - Raw prediction: {result['raw_prediction']:.4f}")
        
        if result['class'] == 'rotten':
            print("   [OK] Correct classification!")
        else:
            print("   [ERROR] Incorrect classification!")
    
    # Test batch processing
    if fresh_path and rotten_path:
        print(f"\n📦 Testing Batch Classification...")
        fresh_img = cv2.cvtColor(cv2.imread(fresh_path), cv2.COLOR_BGR2RGB)
        rotten_img = cv2.cvtColor(cv2.imread(rotten_path), cv2.COLOR_BGR2RGB)
        
        results = classifier.classify_batch([fresh_img, rotten_img])
        
        print(f"   Batch results:")
        print(f"   1. {results[0]['class'].upper()} ({results[0]['confidence']*100:.2f}%)")
        print(f"   2. {results[1]['class'].upper()} ({results[1]['confidence']*100:.2f}%)")
    
    print("\n" + "="*70)
    print("[SUCCESS] TEST SELESAI!")
    print("="*70)


if __name__ == "__main__":
    test_classifier()
