"""
================================================================================
APPLE DETECTOR MODULE - R-CNN DETECTION WITH FALLBACK SYSTEM
================================================================================
Module untuk mendeteksi lokasi apel dalam gambar menggunakan Faster R-CNN
dengan robust fallback system untuk mengatasi model loading failures

Menggunakan:
- TensorFlow Hub pre-trained Faster R-CNN model (primary)
- Alternative TensorFlow Hub models (fallback)
- Local SavedModel support (offline fallback)
- Classification-only mode (graceful degradation)

Output:
- Bounding boxes (koordinat)
- Confidence scores
================================================================================
"""

import tensorflow as tf
import tensorflow_hub as hub
import numpy as np
import cv2
import os
from typing import List, Dict, Tuple, Optional
from .model_loader import ModelLoader
from .model_config import ModelConfig, LoadingResult, DEFAULT_MODEL_CONFIG
from .recovery_logger import RecoveryLogger
from .config_loader import ConfigLoader

class AppleDetector:
    """
    Detector untuk mendeteksi lokasi apel dalam gambar menggunakan Faster R-CNN
    dengan robust fallback system
    """
    
    def __init__(self, model_config: ModelConfig = None, enable_fallbacks: bool = True, config_file: str = None):
        """
        Initialize detector dengan fallback system
        
        Args:
            model_config: Konfigurasi model (default: load dari config file)
            enable_fallbacks: Enable fallback mechanisms (default: True)
            config_file: Path ke config file (default: config.json)
        """
        print("Initializing Apple Detector with Fallback System...")
        
        # Load configuration
        config_loader = ConfigLoader(config_file or "config.json")
        
        # Use config dari file jika model_config tidak provided
        if model_config is None:
            model_config = config_loader.get_model_config()
        
        # Get fallback settings dari config
        fallback_settings = config_loader.get_fallback_settings()
        if enable_fallbacks is True:  # Only override jika explicitly True
            enable_fallbacks = fallback_settings.get("enable_fallbacks", True)
        
        self.config = model_config
        self.enable_fallbacks = enable_fallbacks
        self.model_loader = ModelLoader()
        self.recovery_logger = RecoveryLogger()
        
        # Initialize model dengan fallback system
        self.model = None
        self.model_type = "unknown"
        self.model_source = "unknown"
        
        loading_result = self._load_model_with_fallbacks()
        
        if not loading_result.success:
            error_msg = self._generate_comprehensive_error_message(loading_result)
            print(f"❌ {error_msg}")
            raise RuntimeError(error_msg)
        
        self.model = loading_result.model
        self.model_type = loading_result.model_type
        self.model_source = loading_result.source
        
        print(f"✅ Model berhasil di-load dari: {self.model_source}")
        print(f"   Model type: {self.model_type}")
    
    def _load_model_with_fallbacks(self) -> LoadingResult:
        """
        Load model dengan comprehensive fallback system
        
        Returns:
            LoadingResult dengan status dan model jika berhasil
        """
        print("\n" + "="*60)
        print("STARTING MODEL LOADING WITH FALLBACK SYSTEM")
        print("="*60)
        
        # Step 1: Try primary TensorFlow Hub model
        print("\n[STEP 1] Trying primary TensorFlow Hub model...")
        result = self.model_loader.load_from_tfhub(self.config.primary_url)
        
        if result.success:
            print("✅ Primary model loaded successfully!")
            self.recovery_logger.log_successful_recovery(
                "primary_tfhub", 
                result.model_type, 
                result.source
            )
            return result
        
        print(f"❌ Primary model failed: {result.error_message}")
        self.recovery_logger.log_recovery_attempt("primary_tfhub", False, {
            'error': result.error_message,
            'source': result.source
        })
        
        # Step 2: Try alternative TensorFlow Hub models (jika enabled)
        if self.enable_fallbacks and self.config.alternative_urls:
            print("\n[STEP 2] Trying alternative TensorFlow Hub models...")
            result = self.model_loader.load_from_alternatives(self.config.alternative_urls)
            
            if result.success:
                print("✅ Alternative model loaded successfully!")
                self.recovery_logger.log_successful_recovery(
                    "alternative_tfhub", 
                    result.model_type, 
                    result.source
                )
                return result
            
            print(f"❌ Alternative models failed: {result.error_message}")
        
        # Step 3: Try local model (jika available)
        if self.enable_fallbacks and self.config.local_model_path:
            print("\n[STEP 3] Trying local model...")
            result = self.model_loader.load_local_model(self.config.local_model_path)
            
            if result.success:
                print("✅ Local model loaded successfully!")
                self.recovery_logger.log_successful_recovery(
                    "local_model", 
                    result.model_type, 
                    result.source
                )
                return result
            
            print(f"❌ Local model failed: {result.error_message}")
        
        # Step 4: Classification-only mode (graceful degradation)
        if self.enable_fallbacks:
            print("\n[STEP 4] Attempting classification-only mode...")
            result = self._setup_classification_only_mode()
            
            if result.success:
                print("✅ Classification-only mode activated!")
                self.recovery_logger.log_successful_recovery(
                    "classification_fallback", 
                    result.model_type, 
                    result.source
                )
                return result
        
        # All fallbacks failed
        print("\n❌ ALL FALLBACK OPTIONS FAILED")
        return LoadingResult(
            success=False,
            model=None,
            model_type="failed",
            source="all_failed",
            error_message="All model loading attempts failed",
            recovery_steps=[
                "1. Check internet connection",
                "2. Clear TensorFlow Hub cache manually",
                "3. Download and setup local model",
                "4. Contact support for assistance"
            ]
        )
    
    def set_local_model_path(self, local_path: str) -> bool:
        """
        Set local model path untuk fallback
        
        Args:
            local_path: Path ke local SavedModel directory
            
        Returns:
            True jika path valid dan model bisa di-load
        """
        try:
            if os.path.exists(local_path):
                self.config.local_model_path = local_path
                print(f"✅ Local model path set: {local_path}")
                return True
            else:
                print(f"❌ Local model path tidak ditemukan: {local_path}")
                return False
        except Exception as e:
            print(f"❌ Error setting local model path: {e}")
            return False
    
    def _setup_classification_only_mode(self) -> LoadingResult:
        """
        Setup classification-only mode sebagai final fallback
        """
        try:
            # Check if ada existing classification model
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
            classification_model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')
            
            if os.path.exists(classification_model_path):
                print(f"[CLASSIFICATION] Found existing classification model: {classification_model_path}")
                # Load classification model (ini akan digunakan untuk fallback detection)
                classification_model = tf.keras.models.load_model(classification_model_path)
                
                return LoadingResult(
                    success=True,
                    model=classification_model,  # Store classification model
                    model_type="classification_only",
                    source="classification_fallback",
                    error_message=None,
                    recovery_steps=[]
                )
            else:
                return LoadingResult(
                    success=False,
                    model=None,
                    model_type="classification_only",
                    source="classification_not_available",
                    error_message="No classification model available for fallback",
                    recovery_steps=[
                        "1. Train classification model first",
                        "2. Download pre-trained classification model",
                        "3. Use manual image analysis"
                    ]
                )
                
        except Exception as e:
            return LoadingResult(
                success=False,
                model=None,
                model_type="classification_only",
                source="classification_failed",
                error_message=f"Classification fallback failed: {e}",
                recovery_steps=[
                    "1. Check classification model file",
                    "2. Retrain classification model",
                    "3. Use manual image analysis"
                ]
            )
    
    def _generate_comprehensive_error_message(self, result: LoadingResult) -> str:
        """
        Generate comprehensive error message dengan troubleshooting steps
        """
        cache_location = self.model_loader.cache_manager.cache_dir
        
        error_msg = f"""
APPLE DETECTOR INITIALIZATION FAILED

Error Details:
- Source: {result.source}
- Message: {result.error_message}
- Model Type: {result.model_type}

TensorFlow Hub Cache Location:
{cache_location}

Troubleshooting Steps:
"""
        
        for i, step in enumerate(result.recovery_steps, 1):
            error_msg += f"\n{step}"
        
        error_msg += f"""

Manual Cache Clearing:
1. Close this application
2. Delete folder: {cache_location}
3. Restart application

For Support:
- Check internet connection
- Verify TensorFlow and TensorFlow Hub versions
- Try running with enable_fallbacks=True
"""
        
        return error_msg
    
    def save_model_locally(self, save_path: str) -> bool:
        """
        Save current loaded model ke local directory untuk future fallback
        
        Args:
            save_path: Directory path untuk save model
            
        Returns:
            True jika berhasil save
        """
        try:
            if self.model is None:
                print("❌ No model loaded to save")
                return False
            
            if self.model_type == "classification_only":
                print("❌ Cannot save classification model as object detection model")
                return False
            
            # Create directory jika belum ada
            os.makedirs(save_path, exist_ok=True)
            
            # Save model dalam SavedModel format
            tf.saved_model.save(self.model, save_path)
            
            print(f"✅ Model saved locally: {save_path}")
            print(f"   Model type: {self.model_type}")
            print(f"   Source: {self.model_source}")
            
            # Update config untuk use local model
            self.config.local_model_path = save_path
            
            return True
            
        except Exception as e:
            print(f"❌ Error saving model locally: {e}")
            return False
    
    def preprocess(self, image: np.ndarray) -> tf.Tensor:
        """
        Preprocess image untuk input ke R-CNN model
        
        Args:
            image: Input image (numpy array, RGB format)
        
        Returns:
            Preprocessed tensor siap untuk inference
        """
        # Ensure image is RGB
        if len(image.shape) == 2:  # Grayscale
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:  # RGBA
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
        
        # Convert ke tensor dan add batch dimension
        input_tensor = tf.convert_to_tensor(image, dtype=tf.uint8)
        input_tensor = input_tensor[tf.newaxis, ...]
        
        return input_tensor
    
    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        Detect apel dalam gambar dengan support untuk different model types
        
        Args:
            image: Input image (numpy array, RGB format)
        
        Returns:
            List of detections, each containing:
            - 'bbox': [y1, x1, y2, x2] (normalized coordinates 0-1)
            - 'bbox_pixels': [x1, y1, x2, y2] (pixel coordinates)
            - 'confidence': float (0-1)
            - 'class_id': int (class ID dari COCO dataset)
        """
        if self.model_type == "classification_only":
            return self._detect_classification_only(image)
        else:
            return self._detect_object_detection(image)
    
    def _detect_object_detection(self, image: np.ndarray) -> List[Dict]:
        """
        Object detection menggunakan R-CNN atau SSD models
        """
        # Preprocess image
        input_tensor = self.preprocess(image)
        
        # Run detection
        detections = self.model(input_tensor)
        
        # Extract results
        scores = detections['detection_scores'][0].numpy()
        boxes = detections['detection_boxes'][0].numpy()  # [y1, x1, y2, x2] normalized
        classes = detections['detection_classes'][0].numpy()
        
        # Filter by confidence threshold
        high_conf_mask = scores >= self.config.confidence_threshold
        
        # Get image dimensions
        height, width = image.shape[:2]
        
        # Build result list
        results = []
        for i in range(len(scores)):
            if high_conf_mask[i]:
                # Normalized coordinates
                y1, x1, y2, x2 = boxes[i]
                
                # Convert to pixel coordinates
                x1_pixel = int(x1 * width)
                y1_pixel = int(y1 * height)
                x2_pixel = int(x2 * width)
                y2_pixel = int(y2 * height)
                
                detection = {
                    'bbox': boxes[i].tolist(),  # Normalized [y1, x1, y2, x2]
                    'bbox_pixels': [x1_pixel, y1_pixel, x2_pixel, y2_pixel],  # Pixel [x1, y1, x2, y2]
                    'confidence': float(scores[i]),
                    'class_id': int(classes[i])
                }
                results.append(detection)
        
        return results
    
    def _detect_classification_only(self, image: np.ndarray) -> List[Dict]:
        """
        Fallback detection menggunakan classification model
        Ini akan classify entire image dan return single bounding box jika fresh apple
        """
        try:
            # Resize image untuk classification model (224x224)
            image_resized = cv2.resize(image, (224, 224))
            image_normalized = image_resized.astype(np.float32) / 255.0
            image_batch = np.expand_dims(image_normalized, axis=0)
            
            # Run classification
            prediction = self.model.predict(image_batch, verbose=0)
            confidence = float(prediction[0][0])
            
            # Jika confidence > threshold dan prediction menunjukkan fresh apple
            if confidence > self.config.confidence_threshold:
                # Return single bounding box covering most of the image
                height, width = image.shape[:2]
                
                # Create bounding box covering 80% of image (centered)
                margin_x = int(width * 0.1)
                margin_y = int(height * 0.1)
                
                detection = {
                    'bbox': [0.1, 0.1, 0.9, 0.9],  # Normalized coordinates
                    'bbox_pixels': [margin_x, margin_y, width - margin_x, height - margin_y],
                    'confidence': confidence,
                    'class_id': 1,  # Fresh apple class
                    'detection_method': 'classification_fallback'
                }
                
                return [detection]
            else:
                return []  # No detection
                
        except Exception as e:
            print(f"❌ Classification fallback error: {e}")
            return []
    
    def draw_detections(self, image: np.ndarray, detections: List[Dict], 
                       color: Tuple[int, int, int] = (0, 255, 0), 
                       thickness: int = 2) -> np.ndarray:
        """
        Draw bounding boxes pada image
        
        Args:
            image: Input image (numpy array, RGB format)
            detections: List of detections dari detect()
            color: Color untuk bounding box (R, G, B)
            thickness: Thickness garis bounding box
        
        Returns:
            Image dengan bounding boxes
        """
        # Copy image agar tidak modify original
        result_image = image.copy()
        
        for detection in detections:
            # Get pixel coordinates
            x1, y1, x2, y2 = detection['bbox_pixels']
            confidence = detection['confidence']
            
            # Draw bounding box
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, thickness)
            
            # Draw confidence score
            label = f"{confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            
            # Background untuk text
            cv2.rectangle(result_image, 
                         (x1, y1 - label_size[1] - 5), 
                         (x1 + label_size[0], y1), 
                         color, -1)
            
            # Text
            cv2.putText(result_image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return result_image


# Test function
def test_detector():
    """
    Test function untuk verify detector works
    """
    import os
    
    print("\n" + "="*70)
    print("TEST APPLE DETECTOR")
    print("="*70)
    
    # Initialize detector
    detector = AppleDetector(confidence_threshold=0.3)
    
    # Find sample image
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))
    
    possible_paths = [
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).jpg'),
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).png'),
        os.path.join(project_root, 'dataset_split', 'test', 'FreshApple', 'freshApple (811).png'),
    ]
    
    image_path = None
    for path in possible_paths:
        if os.path.exists(path):
            image_path = path
            break
    
    if image_path is None:
        print("❌ Sample image tidak ditemukan")
        return
    
    print(f"\n📷 Loading image: {os.path.basename(image_path)}")
    
    # Load image
    image = cv2.imread(image_path)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    print(f"   Image shape: {image_rgb.shape}")
    
    # Detect
    print("\n🔍 Running detection...")
    detections = detector.detect(image_rgb)
    
    print(f"\n✅ Detection complete!")
    print(f"   Found {len(detections)} detections")
    
    if len(detections) > 0:
        print("\n   Detections:")
        for i, det in enumerate(detections):
            print(f"   {i+1}. Confidence: {det['confidence']:.3f}, BBox: {det['bbox_pixels']}")
        
        # Draw detections
        result_image = detector.draw_detections(image_rgb, detections)
        
        # Save result
        output_path = os.path.join(project_root, 'results', 'test_detection.jpg')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        result_bgr = cv2.cvtColor(result_image, cv2.COLOR_RGB2BGR)
        cv2.imwrite(output_path, result_bgr)
        print(f"\n💾 Result saved to: {output_path}")
    
    print("\n" + "="*70)
    print("✅ TEST SELESAI!")
    print("="*70)


if __name__ == "__main__":
    test_detector()
