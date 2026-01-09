"""
================================================================================
MODEL LOADER WITH FALLBACK SUPPORT
================================================================================
Robust model loader dengan multiple fallback strategies
"""

import tensorflow as tf
import tensorflow_hub as hub
import os
import time
from typing import Optional, List
from .cache_manager import CacheManager
from .model_config import LoadingResult


class ModelLoader:
    """Robust model loader dengan retry dan fallback capabilities"""
    
    def __init__(self):
        self.cache_manager = CacheManager()
    
    def load_from_tfhub(self, url: str, max_retries: int = 3) -> LoadingResult:
        """Load model dari TensorFlow Hub dengan retry logic"""
        
        for attempt in range(max_retries):
            try:
                print(f"[LOADING] Attempt {attempt + 1}/{max_retries}: {url}")
                
                # Ensure cache directory exists
                self.cache_manager.ensure_cache_dir_exists()
                
                # Check dan manage cache space
                if not self.cache_manager.has_sufficient_space(500):  # 500MB minimum
                    print("[CACHE] Insufficient space, cleaning old models...")
                    cleaned = self.cache_manager.cleanup_old_models(30)  # Clean models older than 30 days
                    print(f"[CACHE] Cleaned {cleaned} old models")
                    
                    # Check space again
                    if not self.cache_manager.has_sufficient_space(500):
                        print("⚠️ Warning: Still insufficient space, download might fail")
                
                # Load model
                model = hub.load(url)
                
                # Verify model integrity
                if self.verify_model_integrity(model):
                    print("✅ Model loaded and verified successfully!")
                    return LoadingResult(
                        success=True,
                        model=model,
                        model_type="faster_rcnn",
                        source="tfhub_primary" if attempt == 0 else "tfhub_retry",
                        error_message=None,
                        recovery_steps=[]
                    )
                else:
                    raise ValueError("Model failed integrity check")
                    
            except Exception as e:
                print(f"❌ Attempt {attempt + 1} failed: {e}")
                
                # Generate specific error message
                error_msg, recovery_steps = self.generate_specific_error_message(e, f"TensorFlow Hub loading attempt {attempt + 1}")
                
                # Jika ini bukan attempt terakhir, coba clear cache
                if attempt < max_retries - 1:
                    if attempt == 0:
                        print("[RECOVERY] Clearing specific model cache and retrying...")
                        self.cache_manager.clear_corrupted_cache(url)
                    else:
                        print("[RECOVERY] Clearing entire cache and retrying...")
                        self.cache_manager.clear_all_cache()
                    time.sleep(1)  # Brief delay sebelum retry
                
                last_error = error_msg
                last_recovery_steps = recovery_steps
        
        # Semua attempts gagal
        return LoadingResult(
            success=False,
            model=None,
            model_type="unknown",
            source="tfhub_failed",
            error_message=f"Failed to load from TensorFlow Hub after {max_retries} attempts: {last_error}",
            recovery_steps=last_recovery_steps if 'last_recovery_steps' in locals() else [
                f"1. Check internet connection",
                f"2. Clear TensorFlow Hub cache manually: {self.cache_manager.cache_dir}",
                f"3. Try alternative model URLs",
                f"4. Use local model if available"
            ]
        )
    
    def load_from_alternatives(self, alternative_urls: List[str]) -> LoadingResult:
        """Try loading dari alternative URLs"""
        
        for i, url in enumerate(alternative_urls):
            print(f"[FALLBACK] Trying alternative model {i+1}/{len(alternative_urls)}: {url}")
            
            result = self.load_from_tfhub(url, max_retries=2)
            if result.success:
                result.source = "tfhub_alternative"
                result.model_type = self._detect_model_type(url)
                return result
        
        # Semua alternatives gagal
        return LoadingResult(
            success=False,
            model=None,
            model_type="unknown",
            source="tfhub_alternatives_failed",
            error_message="All alternative TensorFlow Hub models failed to load",
            recovery_steps=[
                "1. Check internet connection",
                "2. Try using local model",
                "3. Use classification-only mode",
                f"4. Clear entire TensorFlow Hub cache: {self.cache_manager.cache_dir}"
            ]
        )
    
    def load_local_model(self, model_path: str) -> LoadingResult:
        """Load model dari local SavedModel"""
        
        try:
            if not os.path.exists(model_path):
                return LoadingResult(
                    success=False,
                    model=None,
                    model_type="unknown",
                    source="local_not_found",
                    error_message=f"Local model not found: {model_path}",
                    recovery_steps=[
                        "1. Check if local model path is correct",
                        "2. Download and save a model locally",
                        "3. Use classification-only mode"
                    ]
                )
            
            print(f"[LOCAL] Loading local model: {model_path}")
            model = tf.saved_model.load(model_path)
            
            if self.verify_model_integrity(model):
                print("✅ Local model loaded successfully!")
                return LoadingResult(
                    success=True,
                    model=model,
                    model_type="local_saved_model",
                    source="local",
                    error_message=None,
                    recovery_steps=[]
                )
            else:
                raise ValueError("Local model failed integrity check")
                
        except Exception as e:
            return LoadingResult(
                success=False,
                model=None,
                model_type="unknown",
                source="local_failed",
                error_message=f"Failed to load local model: {e}",
                recovery_steps=[
                    "1. Check if model files are corrupted",
                    "2. Re-download the model",
                    "3. Use classification-only mode"
                ]
            )
    
    def verify_model_integrity(self, model: tf.Module) -> bool:
        """Verify bahwa model loaded dengan benar"""
        try:
            # Basic checks
            if model is None:
                return False
            
            # Check if model has callable signature
            if hasattr(model, 'signatures'):
                signatures = model.signatures
                if len(signatures) == 0:
                    print("⚠️ Warning: Model has no signatures")
                    return False
            
            # Try to get model info (ini akan fail jika model corrupted)
            _ = str(model)
            
            return True
            
        except Exception as e:
            print(f"❌ Model integrity check failed: {e}")
            return False
    
    def _detect_model_type(self, url: str) -> str:
        """Detect model type dari URL"""
        url_lower = url.lower()
        
        if 'faster_rcnn' in url_lower:
            return 'faster_rcnn'
        elif 'ssd' in url_lower:
            return 'ssd'
        elif 'yolo' in url_lower:
            return 'yolo'
        else:
            return 'object_detection'
    
    def generate_specific_error_message(self, error: Exception, context: str) -> tuple:
        """
        Generate specific error message dan recovery steps berdasarkan error type
        
        Args:
            error: Exception yang terjadi
            context: Context dimana error terjadi
            
        Returns:
            Tuple of (error_message, recovery_steps)
        """
        error_str = str(error).lower()
        
        # Network-related errors
        if any(keyword in error_str for keyword in ['connection', 'network', 'timeout', 'dns', 'resolve']):
            return (
                f"Network connection error in {context}: {error}",
                [
                    "1. Check your internet connection",
                    "2. Try using a VPN if behind firewall",
                    "3. Wait and retry - TensorFlow Hub might be temporarily down",
                    "4. Use local model if available"
                ]
            )
        
        # Cache corruption errors
        elif any(keyword in error_str for keyword in ['corrupted', 'incomplete', 'invalid', 'saved_model']):
            cache_path = self.cache_manager.get_tfhub_cache_dir()
            return (
                f"Model cache corruption detected in {context}: {error}",
                [
                    f"1. Clear TensorFlow Hub cache: {cache_path}",
                    "2. Restart the application",
                    "3. Ensure sufficient disk space",
                    "4. Check file system integrity"
                ]
            )
        
        # Permission errors
        elif any(keyword in error_str for keyword in ['permission', 'access', 'denied']):
            return (
                f"File permission error in {context}: {error}",
                [
                    "1. Run application as administrator",
                    "2. Check folder permissions",
                    "3. Change TensorFlow Hub cache directory",
                    "4. Use local model in accessible location"
                ]
            )
        
        # Disk space errors
        elif any(keyword in error_str for keyword in ['space', 'disk', 'storage', 'full']):
            return (
                f"Insufficient disk space in {context}: {error}",
                [
                    "1. Free up disk space",
                    "2. Clean old TensorFlow Hub cache",
                    "3. Move cache to different drive",
                    "4. Use smaller model or local model"
                ]
            )
        
        # Model format/compatibility errors
        elif any(keyword in error_str for keyword in ['incompatible', 'version', 'signature', 'tensor']):
            return (
                f"Model compatibility error in {context}: {error}",
                [
                    "1. Update TensorFlow and TensorFlow Hub",
                    "2. Try alternative model URLs",
                    "3. Clear model cache and re-download",
                    "4. Use local compatible model"
                ]
            )
        
        # Generic error
        else:
            return (
                f"Unexpected error in {context}: {error}",
                [
                    "1. Check TensorFlow installation",
                    "2. Clear TensorFlow Hub cache",
                    "3. Try alternative models",
                    "4. Contact support with error details"
                ]
            )