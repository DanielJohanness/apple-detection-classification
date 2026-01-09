"""
================================================================================
RECOVERY LOGGER
================================================================================
Logger untuk tracking recovery methods dan user notifications
"""

import logging
import os
from datetime import datetime
from typing import Dict, List


class RecoveryLogger:
    """Logger untuk tracking model loading recovery"""
    
    def __init__(self, log_file: str = None):
        """
        Initialize recovery logger
        
        Args:
            log_file: Path ke log file (optional)
        """
        self.recovery_history = []
        
        # Setup logging
        if log_file is None:
            # Default log file di project root
            script_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
            log_file = os.path.join(project_root, 'results', 'recovery_log.txt')
        
        # Ensure log directory exists
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # Setup logger
        self.logger = logging.getLogger('AppleDetectorRecovery')
        self.logger.setLevel(logging.INFO)
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers jika belum ada
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def log_recovery_attempt(self, method: str, success: bool, details: Dict = None):
        """
        Log recovery attempt
        
        Args:
            method: Recovery method yang dicoba
            success: Apakah berhasil
            details: Additional details
        """
        timestamp = datetime.now().isoformat()
        
        recovery_record = {
            'timestamp': timestamp,
            'method': method,
            'success': success,
            'details': details or {}
        }
        
        self.recovery_history.append(recovery_record)
        
        # Log to file dan console
        status = "SUCCESS" if success else "FAILED"
        message = f"Recovery attempt - Method: {method}, Status: {status}"
        
        if details:
            message += f", Details: {details}"
        
        if success:
            self.logger.info(message)
        else:
            self.logger.warning(message)
    
    def log_successful_recovery(self, method: str, model_type: str, source: str):
        """
        Log successful recovery dengan details
        
        Args:
            method: Recovery method yang berhasil
            model_type: Type of model yang berhasil di-load
            source: Source dari model
        """
        details = {
            'model_type': model_type,
            'source': source,
            'recovery_method': method
        }
        
        self.log_recovery_attempt(method, True, details)
        
        # User notification
        notification = f"""
🎉 MODEL RECOVERY SUCCESSFUL!

Recovery Method: {method}
Model Type: {model_type}
Model Source: {source}
Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

The Apple Detector is now ready to use with the recovered model.
"""
        
        print(notification)
        self.logger.info(f"User notification sent for successful recovery: {method}")
    
    def get_recovery_summary(self) -> Dict:
        """
        Get summary of recovery attempts
        
        Returns:
            Dictionary dengan recovery statistics
        """
        if not self.recovery_history:
            return {
                'total_attempts': 0,
                'successful_attempts': 0,
                'failed_attempts': 0,
                'success_rate': 0.0,
                'most_successful_method': None
            }
        
        total = len(self.recovery_history)
        successful = sum(1 for record in self.recovery_history if record['success'])
        failed = total - successful
        success_rate = (successful / total) * 100 if total > 0 else 0
        
        # Find most successful method
        method_success = {}
        for record in self.recovery_history:
            if record['success']:
                method = record['method']
                method_success[method] = method_success.get(method, 0) + 1
        
        most_successful = max(method_success.items(), key=lambda x: x[1])[0] if method_success else None
        
        return {
            'total_attempts': total,
            'successful_attempts': successful,
            'failed_attempts': failed,
            'success_rate': success_rate,
            'most_successful_method': most_successful,
            'method_success_count': method_success
        }
    
    def generate_user_notification(self, recovery_method: str, model_info: Dict) -> str:
        """
        Generate user-friendly notification message
        
        Args:
            recovery_method: Method yang berhasil
            model_info: Information tentang model
            
        Returns:
            Formatted notification message
        """
        notification = f"""
┌─────────────────────────────────────────────────────────────┐
│                    🔧 RECOVERY SUCCESSFUL                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Recovery Method: {recovery_method:<42} │
│  Model Type:      {model_info.get('type', 'Unknown'):<42} │
│  Model Source:    {model_info.get('source', 'Unknown'):<42} │
│  Status:          Ready for use                             │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  The Apple Detector has successfully recovered from the     │
│  initial loading failure and is now ready to detect apples │
│  in your images.                                            │
└─────────────────────────────────────────────────────────────┘
"""
        return notification