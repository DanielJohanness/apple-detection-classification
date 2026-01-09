"""
================================================================================
TENSORFLOW HUB CACHE MANAGER
================================================================================
Utility untuk mengelola cache TensorFlow Hub
"""

import os
import shutil
import tempfile
import hashlib
from typing import Optional
from pathlib import Path


class CacheManager:
    """Manager untuk TensorFlow Hub cache operations"""
    
    def __init__(self):
        self.cache_dir = self.get_tfhub_cache_dir()
    
    def get_tfhub_cache_dir(self) -> str:
        """Get TensorFlow Hub cache directory"""
        # TensorFlow Hub menggunakan TFHUB_CACHE_DIR atau default ke temp
        cache_dir = os.environ.get('TFHUB_CACHE_DIR')
        if cache_dir:
            return cache_dir
        
        # Default locations
        temp_dir = tempfile.gettempdir()
        return os.path.join(temp_dir, 'tfhub_modules')
    
    def get_model_cache_path(self, model_url: str) -> str:
        """Get cache path untuk specific model URL"""
        # TensorFlow Hub menggunakan hash dari URL untuk cache directory
        url_hash = hashlib.sha1(model_url.encode()).hexdigest()
        return os.path.join(self.cache_dir, url_hash)
    
    def clear_corrupted_cache(self, model_url: str) -> bool:
        """Clear corrupted cache untuk specific model"""
        try:
            model_cache_path = self.get_model_cache_path(model_url)
            
            if os.path.exists(model_cache_path):
                print(f"[CACHE] Clearing corrupted cache: {model_cache_path}")
                
                # Force remove dengan retry untuk Windows
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        shutil.rmtree(model_cache_path)
                        print("✅ Cache cleared successfully")
                        return True
                    except PermissionError as e:
                        if attempt < max_retries - 1:
                            print(f"   Retry {attempt + 1}/{max_retries} - Permission error, retrying...")
                            import time
                            time.sleep(1)
                        else:
                            print(f"❌ Permission error clearing cache: {e}")
                            return False
                    except Exception as e:
                        print(f"❌ Error clearing cache: {e}")
                        return False
            else:
                print(f"[CACHE] No cache found for model: {model_url}")
                return True
                
        except Exception as e:
            print(f"❌ Failed to clear cache: {e}")
            return False
    
    def clear_all_cache(self) -> bool:
        """Clear entire TensorFlow Hub cache (nuclear option)"""
        try:
            if os.path.exists(self.cache_dir):
                print(f"[CACHE] Clearing entire cache directory: {self.cache_dir}")
                shutil.rmtree(self.cache_dir)
                print("✅ Entire cache cleared successfully")
                return True
            else:
                print("[CACHE] Cache directory doesn't exist")
                return True
        except Exception as e:
            print(f"❌ Failed to clear entire cache: {e}")
            return False
    
    def ensure_cache_dir_exists(self) -> bool:
        """Ensure cache directory exists dengan proper permissions"""
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
            return True
        except Exception as e:
            print(f"❌ Failed to create cache directory: {e}")
            return False
    
    def get_cache_size(self) -> int:
        """Get total cache size dalam bytes"""
        total_size = 0
        try:
            if os.path.exists(self.cache_dir):
                for dirpath, dirnames, filenames in os.walk(self.cache_dir):
                    for filename in filenames:
                        filepath = os.path.join(dirpath, filename)
                        if os.path.exists(filepath):
                            total_size += os.path.getsize(filepath)
        except Exception as e:
            print(f"❌ Error calculating cache size: {e}")
        
        return total_size
    
    def cleanup_old_models(self, max_age_days: int = 30) -> int:
        """Clean up old unused models dari cache"""
        import time
        
        cleaned_count = 0
        current_time = time.time()
        max_age_seconds = max_age_days * 24 * 60 * 60
        
        try:
            if not os.path.exists(self.cache_dir):
                return 0
            
            for item in os.listdir(self.cache_dir):
                item_path = os.path.join(self.cache_dir, item)
                
                if os.path.isdir(item_path):
                    # Check last modified time
                    last_modified = os.path.getmtime(item_path)
                    age = current_time - last_modified
                    
                    if age > max_age_seconds:
                        print(f"[CACHE] Removing old cache: {item}")
                        shutil.rmtree(item_path)
                        cleaned_count += 1
                        
        except Exception as e:
            print(f"❌ Error during cache cleanup: {e}")
        
        return cleaned_count
    
    def has_sufficient_space(self, required_mb: int = 500) -> bool:
        """Check if ada sufficient space untuk download model"""
        try:
            # Cross-platform disk space check
            if hasattr(os, 'statvfs'):  # Unix/Linux/Mac
                statvfs = os.statvfs(self.cache_dir)
                available_bytes = statvfs.f_frsize * statvfs.f_bavail
            else:  # Windows
                import shutil
                total, used, free = shutil.disk_usage(self.cache_dir)
                available_bytes = free
            
            available_mb = available_bytes / (1024 * 1024)
            return available_mb >= required_mb
            
        except Exception as e:
            print(f"❌ Error checking disk space: {e}")
            return True  # Assume sufficient space jika tidak bisa check