"""
================================================================================
BATCH FILE UPDATER - Update Batch File References
================================================================================

This module updates batch files to reflect the new project structure after
reorganization. It handles:
1. Python script path updates (scripts/ -> src/)
2. Directory references
3. Documentation updates about batch file usage

Author: Project Cleanup System
Date: December 2025
================================================================================
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple


class BatchFileUpdater:
    """
    Updater for batch file references after project reorganization
    """
    
    def __init__(self, project_root: str):
        """
        Initialize the batch file updater
        
        Args:
            project_root: Path to the project root directory
        """
        self.project_root = Path(project_root).resolve()
        
        # Define the path mappings for batch files
        self.path_mappings = {
            # Python script mappings
            'src/gui/\demo_gui.py': 'src\\gui\\demo_gui.py',
            'src/gui/demo_gui.py': 'src/gui/demo_gui.py',
            'src/training/\train_cnn.py': 'src\\training\\train_cnn.py',
            'src/training/train_cnn.py': 'src/training/train_cnn.py',
            'src/utils/\split_dataset.py': 'src\\utils\\split_dataset.py',
            'src/utils/split_dataset.py': 'src/utils/split_dataset.py',
            'src/\final_validation.py': 'tests\\test_integration.py',
            'tests/test_integration.py': 'tests/test_integration.py',
            'src/core/\verify_pipeline.py': 'tests\\test_integration.py',
            'tests/test_integration.py': 'tests/test_integration.py',
            'src/core/\verify_detector_tests.py': 'tests\\test_core.py',
            'src/verify_detector_tests.py': 'tests/test_core.py',
            'src/gui/\test_gui_functionality.py': 'tests\\test_gui.py',
            'tests/test_gui.py': 'tests/test_gui.py',
            
            # Directory mappings
            'src/\': 'src\\',
            'src/': 'src/',
        }
        
        # Batch files to update
        self.batch_files = [
            'run_demo.bat',
            'run_training.bat',
            'run_tests.bat',
            'setup.bat',
            'START_HERE.bat'
        ]
    
    def update_all_batch_files(self, dry_run: bool = True) -> Dict[str, Dict]:
        """
        Update all batch files with new path references
        
        Args:
            dry_run: If True, only show what would be changed without making changes
            
        Returns:
            Dictionary with update results for each file
        """
        results = {}
        
        print(f"🔧 {'Simulating' if dry_run else 'Updating'} batch file references...")
        
        for batch_file in self.batch_files:
            file_path = self.project_root / batch_file
            
            if file_path.exists():
                result = self._update_batch_file(file_path, dry_run)
                results[batch_file] = result
                
                if result['modified']:
                    action = "Would update" if dry_run else "Updated"
                    print(f"  ✅ {action} {batch_file} ({result['changes']} changes)")
                else:
                    print(f"  ℹ️  No changes needed for {batch_file}")
            else:
                print(f"  ⚠️  Batch file not found: {batch_file}")
                results[batch_file] = {'exists': False, 'modified': False, 'changes': 0}
        
        return results
    
    def _update_batch_file(self, file_path: Path, dry_run: bool = True) -> Dict:
        """
        Update a single batch file
        
        Args:
            file_path: Path to the batch file
            dry_run: If True, only simulate changes
            
        Returns:
            Dictionary with update results
        """
        try:
            # Read the file with different encodings
            encodings = ['utf-8', 'cp1252', 'latin1']
            content = None
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                raise ValueError(f"Could not decode file with any encoding")
            
            original_content = content
            changes = 0
            
            # Apply path mappings
            for old_path, new_path in self.path_mappings.items():
                if old_path in content:
                    content = content.replace(old_path, new_path)
                    changes += content.count(new_path) - original_content.count(new_path)
            
            # Special handling for specific batch files
            if file_path.name == 'run_demo.bat':
                content = self._update_run_demo_bat(content)
            elif file_path.name == 'run_training.bat':
                content = self._update_run_training_bat(content)
            elif file_path.name == 'run_tests.bat':
                content = self._update_run_tests_bat(content)
            
            modified = content != original_content
            
            # Write back if modified and not dry run
            if modified and not dry_run:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
            
            return {
                'exists': True,
                'modified': modified,
                'changes': changes,
                'original_size': len(original_content),
                'new_size': len(content)
            }
            
        except Exception as e:
            print(f"  ❌ Error updating {file_path.name}: {e}")
            return {
                'exists': True,
                'modified': False,
                'changes': 0,
                'error': str(e)
            }
    
    def _update_run_demo_bat(self, content: str) -> str:
        """
        Update run_demo.bat with specific changes
        
        Args:
            content: Original file content
            
        Returns:
            Updated content
        """
        # Update the main python call
        content = re.sub(
            r'python\s+scripts\\demo_gui\.py',
            'python src\\gui\\demo_gui.py',
            content,
            flags=re.IGNORECASE
        )
        
        # Update error messages to reflect new structure
        content = content.replace(
            'Check if models/FreshApple_model.h5 exists',
            'Check if models/FreshApple_model.h5 exists'
        )
        
        return content
    
    def _update_run_training_bat(self, content: str) -> str:
        """
        Update run_training.bat with specific changes
        
        Args:
            content: Original file content
            
        Returns:
            Updated content
        """
        # Update the main python call
        content = re.sub(
            r'python\s+scripts\\train_cnn\.py',
            'python src\\training\\train_cnn.py',
            content,
            flags=re.IGNORECASE
        )
        
        # Update dataset split reference
        content = re.sub(
            r'python\s+src/split_dataset\.py',
            'python src/utils/split_dataset.py',
            content,
            flags=re.IGNORECASE
        )
        
        return content
    
    def _update_run_tests_bat(self, content: str) -> str:
        """
        Update run_tests.bat with specific changes
        
        Args:
            content: Original file content
            
        Returns:
            Updated content
        """
        # Update all test script references
        test_mappings = {
            'src/\final_validation.py': 'tests\\test_integration.py',
            'src/gui/\test_gui_functionality.py': 'tests\\test_gui.py',
            'src/core/\verify_detector_tests.py': 'tests\\test_core.py',
            'src/core/\verify_pipeline.py': 'tests\\test_integration.py'
        }
        
        for old_path, new_path in test_mappings.items():
            content = content.replace(old_path, new_path)
        
        return content
    
    def create_updated_batch_files(self) -> Dict[str, str]:
        """
        Create updated versions of key batch files with new structure
        
        Returns:
            Dictionary mapping filename to updated content
        """
        updated_files = {}
        
        # Updated run_demo.bat
        updated_files['run_demo.bat'] = '''@echo off
REM ============================================================================
REM Demo GUI Launcher - Klasifikasi Apel CNN & R-CNN
REM ============================================================================
REM File ini akan menjalankan aplikasi GUI demo untuk UAS
REM Updated for new project structure (src/ instead of scripts/)
REM ============================================================================

echo.
echo ============================================================================
echo   KLASIFIKASI APEL - CNN ^& R-CNN DEMO
echo ============================================================================
echo.
echo Starting GUI application...
echo Please wait, loading models may take 10-15 seconds...
echo.

REM Change to project directory
cd /d "%~dp0"

REM Run the GUI application (updated path)
python src\\gui\\demo_gui.py

REM Check if there was an error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================================================
    echo   ERROR: Failed to start application
    echo ============================================================================
    echo.
    echo Possible causes:
    echo   1. Python not installed or not in PATH
    echo   2. Required packages not installed
    echo   3. Model file missing
    echo.
    echo Solutions:
    echo   1. Install Python 3.8+ from python.org
    echo   2. Run: pip install -r requirements.txt
    echo   3. Check if models/FreshApple_model.h5 exists
    echo.
    pause
    exit /b 1
)

echo.
echo Application closed.
pause
'''

        # Updated run_training.bat
        updated_files['run_training.bat'] = '''@echo off
REM ============================================================================
REM Training Script Launcher - CNN Classifier
REM ============================================================================
REM File ini akan menjalankan training CNN classifier
REM Updated for new project structure (src/ instead of scripts/)
REM WARNING: Training memakan waktu ~10-15 menit
REM ============================================================================

echo.
echo ============================================================================
echo   TRAINING CNN CLASSIFIER - KLASIFIKASI APEL
echo ============================================================================
echo.
echo WARNING: Training will take approximately 10-15 minutes
echo.
set /p confirm="Do you want to continue? (Y/N): "

if /i "%confirm%" NEQ "Y" (
    echo Training cancelled.
    pause
    exit /b 0
)

echo.
echo Starting training...
echo This will:
echo   1. Load dataset from dataset_split/
echo   2. Train MobileNetV2 model for 15 epochs
echo   3. Save model to models/FreshApple_model.h5
echo   4. Generate training plot to results/training_plot.png
echo.

REM Change to project directory
cd /d "%~dp0"

REM Run training script (updated path)
python src\\training\\train_cnn.py

REM Check if there was an error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================================================
    echo   ERROR: Training failed
    echo ============================================================================
    echo.
    echo Possible causes:
    echo   1. Dataset not found in dataset_split/
    echo   2. Insufficient memory
    echo   3. TensorFlow not installed properly
    echo.
    echo Solutions:
    echo   1. Run: python src/utils/split_dataset.py (if dataset not split)
    echo   2. Close other applications to free memory
    echo   3. Reinstall: pip install tensorflow
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo   TRAINING COMPLETE!
echo ============================================================================
echo.
echo Model saved to: models/FreshApple_model.h5
echo Training plot saved to: results/training_plot.png
echo.
echo You can now run the demo: run_demo.bat
echo.
pause
'''

        # Updated run_tests.bat
        updated_files['run_tests.bat'] = '''@echo off
REM ============================================================================
REM Test Runner - Comprehensive Testing Suite
REM ============================================================================
REM File ini akan menjalankan semua test untuk validasi sistem
REM Updated for new project structure (tests/ instead of scripts/)
REM ============================================================================

echo.
echo ============================================================================
echo   COMPREHENSIVE TESTING SUITE
echo ============================================================================
echo.

REM Change to project directory
cd /d "%~dp0"

echo Running comprehensive tests...
echo.

REM Test 1: Core functionality tests
echo ============================================================================
echo TEST 1: Core Functionality (Detector, Classifier, Pipeline)
echo ============================================================================
python tests\\test_core.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Core tests failed!
    pause
    exit /b 1
)
echo ✅ Core tests passed!
echo.

REM Test 2: GUI functionality tests  
echo ============================================================================
echo TEST 2: GUI Functionality
echo ============================================================================
python tests\\test_gui.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: GUI tests failed!
    pause
    exit /b 1
)
echo ✅ GUI tests passed!
echo.

REM Test 3: Integration tests
echo ============================================================================
echo TEST 3: Integration Tests (End-to-End)
echo ============================================================================
python tests\\test_integration.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Integration tests failed!
    pause
    exit /b 1
)
echo ✅ Integration tests passed!
echo.

echo ============================================================================
echo   ALL TESTS PASSED! ✅
echo ============================================================================
echo.
echo System is ready for use.
echo You can now run: run_demo.bat
echo.
pause
'''

        return updated_files
    
    def update_documentation_references(self, dry_run: bool = True) -> int:
        """
        Update documentation files that reference batch file usage
        
        Args:
            dry_run: If True, only simulate changes
            
        Returns:
            Number of files updated
        """
        doc_files = [
            'README.md',
            'README_CONSOLIDATED.md',
            'docs/CARA_MENJALANKAN.md',
            'QUICK_REFERENCE.md'
        ]
        
        files_updated = 0
        
        print(f"🔧 {'Simulating' if dry_run else 'Updating'} documentation references...")
        
        for doc_file in doc_files:
            file_path = self.project_root / doc_file
            
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    original_content = content
                    
                    # Update batch file references in documentation
                    updates = {
                        'python src/gui/demo_gui.py': 'python src/gui/demo_gui.py',
                        'python src/training/train_cnn.py': 'python src/training/train_cnn.py',
                        'python src/gui/\demo_gui.py': 'python src\\gui\\demo_gui.py',
                        'python src/training/\train_cnn.py': 'python src\\training\\train_cnn.py',
                        'src/': 'src/',
                        'src/\': 'src\\'
                    }
                    
                    for old_ref, new_ref in updates.items():
                        content = content.replace(old_ref, new_ref)
                    
                    if content != original_content:
                        if not dry_run:
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(content)
                        
                        files_updated += 1
                        action = "Would update" if dry_run else "Updated"
                        print(f"  ✅ {action} {doc_file}")
                
                except Exception as e:
                    print(f"  ❌ Error updating {doc_file}: {e}")
        
        return files_updated


def main():
    """
    Main function for testing the batch file updater
    """
    # Get project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = script_dir
    
    # Initialize updater
    updater = BatchFileUpdater(project_root)
    
    print("=" * 80)
    print("BATCH FILE UPDATER - SIMULATION")
    print("=" * 80)
    
    # Update batch files (dry run)
    batch_results = updater.update_all_batch_files(dry_run=True)
    
    # Update documentation (dry run)
    doc_updates = updater.update_documentation_references(dry_run=True)
    
    # Show summary
    total_batch_files = len([r for r in batch_results.values() if r.get('exists', False)])
    modified_batch_files = len([r for r in batch_results.values() if r.get('modified', False)])
    
    print(f"\n📊 Summary:")
    print(f"   Batch files found: {total_batch_files}")
    print(f"   Batch files that would be modified: {modified_batch_files}")
    print(f"   Documentation files that would be updated: {doc_updates}")
    
    # Show what the updated files would look like
    print(f"\n📄 Preview of updated batch files:")
    updated_files = updater.create_updated_batch_files()
    for filename in updated_files:
        print(f"   - {filename} (updated for new structure)")
    
    return updater


if __name__ == "__main__":
    main()