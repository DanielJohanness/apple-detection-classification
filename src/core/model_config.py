"""
================================================================================
MODEL CONFIGURATION AND DATA MODELS
================================================================================
Data models untuk konfigurasi model dan hasil loading
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple
import tensorflow as tf


@dataclass
class ModelConfig:
    """Konfigurasi untuk model loading dengan fallback options"""
    primary_url: str
    alternative_urls: List[str]
    local_model_path: Optional[str]
    confidence_threshold: float
    input_size: Tuple[int, int]
    model_type: str  # 'faster_rcnn', 'ssd', 'classification_only'


@dataclass
class LoadingResult:
    """Hasil dari proses model loading"""
    success: bool
    model: Optional[tf.Module]
    model_type: str
    source: str  # 'tfhub_primary', 'tfhub_alternative', 'local', 'classification_only'
    error_message: Optional[str]
    recovery_steps: List[str]


# Default model configurations
DEFAULT_MODEL_CONFIG = ModelConfig(
    primary_url="https://tfhub.dev/tensorflow/faster_rcnn/inception_resnet_v2_640x640/1",
    alternative_urls=[
        "https://tfhub.dev/tensorflow/faster_rcnn/resnet50_v1_640x640/1",
        "https://tfhub.dev/tensorflow/ssd_mobilenet_v2/2"
    ],
    local_model_path=None,
    confidence_threshold=0.3,
    input_size=(640, 640),
    model_type="faster_rcnn"
)