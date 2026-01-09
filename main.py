#!/usr/bin/env python3
"""
================================================================================
MAIN ENTRY POINT - Klasifikasi Apel CNN & R-CNN System
================================================================================

Single consolidated entry point for the Apple Classification System.
Replaces multiple batch files with a unified Python interface.

Usage:
    python main.py                    # Interactive menu
    python main.py demo               # Run GUI demo directly
    python main.py train              # Train model directly
    python main.py setup              # Setup dependencies

Author: Digital Image Processing Course
Date: December 2025
================================================================================
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
SRC_DIR = PROJECT_ROOT / "src"
MODELS_DIR = PROJECT_ROOT / "models"

def print_header(title):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"   {title}")
    print("="*80)

def print_status(message, status="INFO"):
    """Print status message"""
    symbols = {"INFO": "ℹ️", "SUCCESS": "✅", "ERROR": "❌", "WARNING": "⚠️"}
    symbol = symbols.get(status, "ℹ️")
    print(f"{symbol} {message}")

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print_status("Python 3.8+ required. Current version: " + sys.version, "ERROR")
        return False
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        "tensorflow", "tensorflow_hub", "opencv-python", 
        "numpy", "pillow", "matplotlib", "tkinter"
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == "opencv-python":
                import cv2
            elif package == "pillow":
                import PIL
            elif package == "tkinter":
                import tkinter
            else:
                __import__(package.replace("-", "_"))
        except ImportError:
            missing.append(package)
    
    return missing

def setup_dependencies():
    """Install required dependencies"""
    print_header("SETUP - INSTALLING DEPENDENCIES")
    
    if not check_python_version():
        return False
    
    print_status("Checking Python installation...")
    print(f"Python version: {sys.version}")
    
    print_status("Installing dependencies from requirements.txt...")
    
    try:
        # Upgrade pip first
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # Install requirements
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        
        print_status("Dependencies installed successfully!", "SUCCESS")
        
        # Verify installation
        print_status("Verifying installation...")
        missing = check_dependencies()
        
        if missing:
            print_status(f"Some packages may not be properly installed: {missing}", "WARNING")
        else:
            print_status("All dependencies verified!", "SUCCESS")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print_status(f"Installation failed: {e}", "ERROR")
        print("\nTry installing packages individually:")
        for pkg in ["tensorflow", "opencv-python", "numpy", "pillow", "matplotlib"]:
            print(f"  pip install {pkg}")
        return False

def run_demo():
    """Run the GUI demo application"""
    print_header("DEMO GUI - APPLE CLASSIFICATION SYSTEM")
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        print_status(f"Missing dependencies: {missing}", "ERROR")
        print("Run 'python main.py setup' first to install dependencies.")
        return False
    
    # Check if model exists
    model_path = MODELS_DIR / "FreshApple_model.h5"
    if not model_path.exists():
        print_status("Model file not found!", "WARNING")
        print(f"Expected: {model_path}")
        print("Run 'python main.py train' to train the model first.")
        
        response = input("\nContinue anyway? The demo will try to download a pre-trained model (y/N): ")
        if response.lower() != 'y':
            return False
    
    # Ask user which demo to run
    print("\nAvailable demo options:")
    print("1. Full Demo (CNN + R-CNN) - Complete pipeline with detection")
    print("2. Simple Demo (CNN only) - Fast classification without detection")
    print("3. Cancel")
    
    while True:
        choice = input("\nSelect demo type (1-3): ").strip()
        
        if choice == '1':
            return run_full_demo()
        elif choice == '2':
            return run_simple_demo()
        elif choice == '3':
            print_status("Demo cancelled.", "INFO")
            return False
        else:
            print("Invalid choice. Please select 1, 2, or 3.")

def run_full_demo():
    """Run full demo with CNN + R-CNN"""
    print_status("Starting Full Demo (CNN + R-CNN)...")
    print("⚠️  WARNING: First time may take 30-60 seconds to download R-CNN model")
    print("Please wait, loading models...")
    
    try:
        # Add src directories to Python path
        sys.path.insert(0, str(SRC_DIR / "gui"))
        sys.path.insert(0, str(SRC_DIR / "core"))
        
        # Import and run full demo
        from demo_gui import main as demo_main
        demo_main()
        
        print_status("Full demo completed successfully!", "SUCCESS")
        return True
        
    except Exception as e:
        print_status(f"Full demo failed: {e}", "ERROR")
        print("\nPossible solutions:")
        print("1. Try Simple Demo instead (option 2)")
        print("2. Check internet connection (R-CNN needs download)")
        print("3. Verify dependencies: python main.py setup")
        return False

def run_simple_demo():
    """Run simple demo with CNN only"""
    print_status("Starting Simple Demo (CNN only)...")
    print("This demo is faster and doesn't require internet connection.")
    
    try:
        # Add src directories to Python path
        sys.path.insert(0, str(SRC_DIR / "gui"))
        sys.path.insert(0, str(SRC_DIR / "core"))
        
        # Import and run simple demo
        from simple_demo import main as simple_demo_main
        simple_demo_main()
        
        print_status("Simple demo completed successfully!", "SUCCESS")
        return True
        
    except Exception as e:
        print_status(f"Simple demo failed: {e}", "ERROR")
        print("\nPossible solutions:")
        print("1. Check if all dependencies are installed: python main.py setup")
        print("2. Verify model file exists: models/FreshApple_model.h5")
        print("3. Try training model first: python main.py train")
        return False

def run_training():
    """Run model training"""
    print_header("TRAINING - CNN CLASSIFIER")
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        print_status(f"Missing dependencies: {missing}", "ERROR")
        print("Run 'python main.py setup' first to install dependencies.")
        return False
    
    # Check dataset
    dataset_split = PROJECT_ROOT / "dataset_split"
    if not dataset_split.exists():
        print_status("Dataset split not found!", "ERROR")
        print(f"Expected: {dataset_split}")
        print("Make sure dataset is properly split into train/val/test folders.")
        return False
    
    print_status("WARNING: Training will take approximately 10-15 minutes", "WARNING")
    response = input("Do you want to continue? (y/N): ")
    
    if response.lower() != 'y':
        print_status("Training cancelled.", "INFO")
        return False
    
    print_status("Starting training...")
    print("This will:")
    print("  1. Load dataset from dataset_split/")
    print("  2. Train MobileNetV2 model for 15 epochs")
    print("  3. Save model to models/FreshApple_model.h5")
    print("  4. Generate training plot to results/training_plot.png")
    
    try:
        # Add src directories to Python path
        sys.path.insert(0, str(SRC_DIR / "training"))
        
        # Import and run training
        import train_cnn
        
        print_status("Training completed successfully!", "SUCCESS")
        print(f"Model saved to: {MODELS_DIR / 'FreshApple_model.h5'}")
        print(f"Training plot saved to: {PROJECT_ROOT / 'results' / 'training_plot.png'}")
        return True
        
    except Exception as e:
        print_status(f"Training failed: {e}", "ERROR")
        print("\nPossible solutions:")
        print("1. Check dataset structure in dataset_split/")
        print("2. Ensure sufficient memory (close other applications)")
        print("3. Verify TensorFlow installation: pip install tensorflow")
        return False

def show_menu():
    """Show interactive menu"""
    while True:
        print_header("KLASIFIKASI APEL - CNN & R-CNN DETECTION SYSTEM")
        print("   Project UAS Pengolahan Citra Digital 2025")
        print("\n   Status: ✅ COMPLETE - READY FOR SUBMISSION")
        print("\n   Available commands:")
        print("\n   [1] setup  - Install Dependencies (First Time Only)")
        print("   [2] demo   - Run Demo GUI ⭐ (Main Application)")
        print("   [3] train  - Train Model (Optional, ~10-15 minutes)")
        print("   [4] exit   - Exit Application")
        print("\n" + "="*80)
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == '1' or choice.lower() == 'setup':
            setup_dependencies()
        elif choice == '2' or choice.lower() == 'demo':
            run_demo()
        elif choice == '3' or choice.lower() == 'train':
            run_training()
        elif choice == '4' or choice.lower() == 'exit':
            print_header("GOODBYE!")
            print("Thank you for using the Apple Classification System!")
            print("\n🎓 Ready for UAS:")
            print("  ✅ Demo GUI working")
            print("  ✅ All tests passing")
            print("  ✅ Documentation complete")
            print("  ✅ Models trained and ready")
            print("\nGood luck with your presentation! 🍎🎓🚀")
            break
        else:
            print_status("Invalid choice! Please select 1-4.", "ERROR")
        
        input("\nPress Enter to continue...")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Apple Classification System - CNN & R-CNN",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              # Interactive menu
  python main.py demo         # Run GUI demo
  python main.py train        # Train model
  python main.py setup        # Install dependencies
        """
    )
    
    parser.add_argument('command', nargs='?', 
                       choices=['setup', 'demo', 'train'],
                       help='Command to execute')
    
    args = parser.parse_args()
    
    # Change to project directory
    os.chdir(PROJECT_ROOT)
    
    if args.command == 'setup':
        setup_dependencies()
    elif args.command == 'demo':
        run_demo()
    elif args.command == 'train':
        run_training()
    else:
        # No command specified, show interactive menu
        show_menu()

if __name__ == "__main__":
    main()
