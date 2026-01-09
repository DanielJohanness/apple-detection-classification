"""
================================================================================
PROCESSING PIPELINE - INTEGRATION MODULE
================================================================================
Module untuk mengintegrasikan R-CNN Detector dan CNN Classifier

Pipeline Flow:
1. Detect apples (R-CNN) → Get bounding boxes
2. Crop each detected region
3. Classify each crop (CNN) → Fresh or Rotten
4. Combine results → Annotated image + detection list

Output:
- Annotated image dengan bounding boxes dan labels
- List of results untuk setiap detection
================================================================================
"""

import numpy as np
import cv2
from typing import List, Dict, Tuple

# Handle imports for both relative and absolute contexts
try:
    from .detector import AppleDetector
    from .classifier import AppleClassifier
except ImportError:
    # Fallback to absolute imports when running as script or in test
    from detector import AppleDetector
    from classifier import AppleClassifier


class ProcessingPipeline:
    """
    Pipeline untuk mengoordinasikan deteksi dan klasifikasi apel
    """
    
    def __init__(self, detector: AppleDetector, classifier: AppleClassifier):
        """
        Initialize pipeline dengan detector dan classifier
        
        Args:
            detector: AppleDetector instance
            classifier: AppleClassifier instance
        """
        print("Initializing Processing Pipeline...")
        self.detector = detector
        self.classifier = classifier
        print("✅ Pipeline ready!")
    
    def process(self, image: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Process image melalui full pipeline: detect → classify → annotate
        
        Args:
            image: Input image (numpy array, RGB format)
        
        Returns:
            Tuple containing:
            - annotated_image: Image dengan bounding boxes dan labels
            - results: List of detection+classification results
                      Each result contains:
                      - 'bbox_pixels': [x1, y1, x2, y2]
                      - 'class': 'fresh' atau 'rotten'
                      - 'confidence_detection': float (R-CNN confidence)
                      - 'confidence_classification': float (CNN confidence)
        """
        print("\n🔄 Processing image through pipeline...")
        
        # Step 1: Detect apples
        print("   1️⃣ Running R-CNN detection...")
        detections = self.detector.detect(image)
        print(f"      Found {len(detections)} detections")
        
        if len(detections) == 0:
            print("      ⚠️ No apples detected")
            return image.copy(), []
        
        # Step 2: Crop and classify each detection
        print("   2️⃣ Classifying each detection...")
        results = []
        crops = []
        
        for i, detection in enumerate(detections):
            # Extract crop from bounding box
            x1, y1, x2, y2 = detection['bbox_pixels']
            
            # Ensure coordinates are within image bounds
            height, width = image.shape[:2]
            x1 = max(0, min(x1, width - 1))
            y1 = max(0, min(y1, height - 1))
            x2 = max(0, min(x2, width))
            y2 = max(0, min(y2, height))
            
            # Skip if bbox is invalid
            if x2 <= x1 or y2 <= y1:
                print(f"      ⚠️ Detection {i+1}: Invalid bbox, skipping")
                continue
            
            # Crop image
            crop = image[y1:y2, x1:x2]
            
            # Skip if crop is too small
            if crop.shape[0] < 10 or crop.shape[1] < 10:
                print(f"      ⚠️ Detection {i+1}: Crop too small, skipping")
                continue
            
            crops.append(crop)
            
            # Store detection info for later
            results.append({
                'bbox_pixels': [x1, y1, x2, y2],
                'confidence_detection': detection['confidence'],
                'detection_index': i
            })
        
        # Classify all crops (batch processing for efficiency)
        if len(crops) > 0:
            classifications = self.classifier.classify_batch(crops)
            
            # Combine detection and classification results
            for i, classification in enumerate(classifications):
                results[i]['class'] = classification['class']
                results[i]['confidence_classification'] = classification['confidence']
                
                print(f"      Detection {i+1}: {classification['class'].upper()} "
                      f"(det: {results[i]['confidence_detection']:.2f}, "
                      f"cls: {classification['confidence']:.2f})")
        
        # Step 3: Annotate image
        print("   3️⃣ Annotating image...")
        annotated_image = self._annotate_image(image, results)
        
        print("   ✅ Processing complete!")
        
        return annotated_image, results
    
    def _annotate_image(self, image: np.ndarray, results: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes dan labels pada image
        
        Args:
            image: Original image (RGB)
            results: List of detection+classification results
        
        Returns:
            Annotated image
        """
        # Copy image agar tidak modify original
        annotated = image.copy()
        
        for result in results:
            x1, y1, x2, y2 = result['bbox_pixels']
            apple_class = result['class']
            conf_det = result['confidence_detection']
            conf_cls = result['confidence_classification']
            
            # Choose color based on class
            # Fresh = Green, Rotten = Red
            if apple_class == 'fresh':
                color = (0, 255, 0)  # Green (RGB)
                label_text = "FRESH"
            else:
                color = (255, 0, 0)  # Red (RGB)
                label_text = "ROTTEN"
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label with confidence scores
            label = f"{label_text} {conf_cls*100:.0f}%"
            
            # Calculate label size
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            thickness = 2
            (label_width, label_height), baseline = cv2.getTextSize(
                label, font, font_scale, thickness
            )
            
            # Draw label background
            label_y = y1 - 10
            if label_y < label_height + 10:
                label_y = y1 + label_height + 10
            
            cv2.rectangle(
                annotated,
                (x1, label_y - label_height - 5),
                (x1 + label_width + 5, label_y + baseline),
                color,
                -1  # Filled
            )
            
            # Draw label text
            cv2.putText(
                annotated,
                label,
                (x1 + 2, label_y - 2),
                font,
                font_scale,
                (255, 255, 255),  # White text
                thickness
            )
        
        return annotated


# Test function
def test_pipeline():
    """
    Test function untuk verify pipeline works end-to-end
    """
    import os
    import time
    
    print("\n" + "="*70)
    print("TEST PROCESSING PIPELINE")
    print("="*70)
    
    # Initialize components
    print("\n📦 Initializing components...")
    try:
        from .detector import AppleDetector
        from .classifier import AppleClassifier
    except ImportError:
        from detector import AppleDetector
        from classifier import AppleClassifier
    
    detector = AppleDetector(confidence_threshold=0.3)
    classifier = AppleClassifier()
    pipeline = ProcessingPipeline(detector, classifier)
    
    # Find sample images
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, '..'))
    
    # Test images
    test_images = [
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).jpg'),
        os.path.join(project_root, 'dataset', 'FreshApple', 'freshApple (1).png'),
        os.path.join(project_root, 'dataset_split', 'test', 'FreshApple', 'freshApple (811).png'),
    ]
    
    # Find first available image
    image_path = None
    for path in test_images:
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
    
    # Process through pipeline
    print("\n" + "-"*70)
    start_time = time.time()
    
    annotated_image, results = pipeline.process(image_rgb)
    
    elapsed_time = time.time() - start_time
    print("-"*70)
    
    # Display results
    print(f"\n📊 Results:")
    print(f"   Processing time: {elapsed_time:.2f} seconds")
    print(f"   Total detections: {len(results)}")
    
    if len(results) > 0:
        print("\n   Detections:")
        for i, result in enumerate(results):
            print(f"   {i+1}. Class: {result['class'].upper()}")
            print(f"      Detection confidence: {result['confidence_detection']:.3f}")
            print(f"      Classification confidence: {result['confidence_classification']:.3f}")
            print(f"      BBox: {result['bbox_pixels']}")
        
        # Save annotated image
        output_path = os.path.join(project_root, 'results', 'pipeline_test.jpg')
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        annotated_bgr = cv2.cvtColor(annotated_image, cv2.COLOR_RGB2BGR)
        cv2.imwrite(output_path, annotated_bgr)
        print(f"\n💾 Annotated image saved to: {output_path}")
    
    print("\n" + "="*70)
    print("✅ TEST SELESAI!")
    print("="*70)


if __name__ == "__main__":
    test_pipeline()
