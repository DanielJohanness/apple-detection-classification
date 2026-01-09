"""
================================================================================
CONFIGURATION LOADER
================================================================================
Loader untuk configuration file dengan fallback ke default values
"""

import json
import os
from typing import Dict, Any
from .model_config import ModelConfig, DEFAULT_MODEL_CONFIG


class ConfigLoader:
    """Loader untuk application configuration"""
    
    def __init__(self, config_file: str = "config.json"):
        """
        Initialize config loader
        
        Args:
            config_file: Path ke config file
        """
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration dari file dengan fallback ke defaults"""
        
        # Default configuration
        default_config = {
            "model_config": {
                "primary_url": DEFAULT_MODEL_CONFIG.primary_url,
                "alternative_urls": DEFAULT_MODEL_CONFIG.alternative_urls,
                "local_model_path": DEFAULT_MODEL_CONFIG.local_model_path,
                "confidence_threshold": DEFAULT_MODEL_CONFIG.confidence_threshold,
                "input_size": list(DEFAULT_MODEL_CONFIG.input_size),
                "model_type": DEFAULT_MODEL_CONFIG.model_type
            },
            "fallback_settings": {
                "enable_fallbacks": True,
                "enable_cache_clearing": True,
                "enable_alternative_models": True,
                "enable_local_fallback": True,
                "enable_classification_fallback": True,
                "max_retries": 3,
                "retry_delay_seconds": 1
            },
            "cache_settings": {
                "auto_cleanup_enabled": True,
                "max_age_days": 30,
                "min_free_space_mb": 500,
                "cache_directory": None
            },
            "logging_settings": {
                "enable_recovery_logging": True,
                "log_file": "results/recovery_log.txt",
                "log_level": "INFO"
            }
        }
        
        # Try to load dari file
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                
                # Merge dengan default config
                merged_config = self._merge_configs(default_config, file_config)
                print(f"✅ Configuration loaded from: {self.config_file}")
                return merged_config
                
            except Exception as e:
                print(f"⚠️ Error loading config file {self.config_file}: {e}")
                print("Using default configuration")
                return default_config
        else:
            print(f"⚠️ Config file not found: {self.config_file}")
            print("Using default configuration")
            return default_config
    
    def _merge_configs(self, default: Dict, file_config: Dict) -> Dict:
        """Merge file config dengan default config"""
        merged = default.copy()
        
        for key, value in file_config.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        
        return merged
    
    def get_model_config(self) -> ModelConfig:
        """Get ModelConfig object dari configuration"""
        model_cfg = self.config["model_config"]
        
        return ModelConfig(
            primary_url=model_cfg["primary_url"],
            alternative_urls=model_cfg["alternative_urls"],
            local_model_path=model_cfg["local_model_path"],
            confidence_threshold=model_cfg["confidence_threshold"],
            input_size=tuple(model_cfg["input_size"]),
            model_type=model_cfg["model_type"]
        )
    
    def get_fallback_settings(self) -> Dict[str, Any]:
        """Get fallback settings"""
        return self.config["fallback_settings"]
    
    def get_cache_settings(self) -> Dict[str, Any]:
        """Get cache settings"""
        return self.config["cache_settings"]
    
    def get_logging_settings(self) -> Dict[str, Any]:
        """Get logging settings"""
        return self.config["logging_settings"]
    
    def update_config(self, section: str, key: str, value: Any) -> bool:
        """
        Update configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            value: New value
            
        Returns:
            True jika berhasil update
        """
        try:
            if section in self.config:
                self.config[section][key] = value
                return True
            else:
                print(f"❌ Unknown config section: {section}")
                return False
        except Exception as e:
            print(f"❌ Error updating config: {e}")
            return False
    
    def save_config(self) -> bool:
        """Save current configuration ke file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            print(f"✅ Configuration saved to: {self.config_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving config: {e}")
            return False