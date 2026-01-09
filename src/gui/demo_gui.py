"""
Aplikasi GUI Demo - Klasifikasi Apel dengan CNN & R-CNN
========================================================

Aplikasi Tkinter untuk mendemonstrasikan sistem deteksi dan klasifikasi apel
menggunakan Faster R-CNN (deteksi) dan MobileNetV2 (klasifikasi).

Author: Digital Image Processing Course
Date: December 2025
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import os
import sys
import threading

# Add src directory to path for imports
script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.dirname(script_dir)  # Go up to src/
sys.path.insert(0, src_dir)

# Import our modules from core
from core.detector import AppleDetector
from core.classifier import AppleClassifier
from core.pipeline import ProcessingPipeline


class AppleDetectionGUI:
    """
    GUI Application untuk Apple Detection & Classification
    
    Features:
    - Browse dan load gambar
    - Display flow pemrosesan (5 stages)
    - Real-time processing dengan threading
    - Visualisasi hasil dengan bounding boxes
    """
    
    def __init__(self, root):
        """Initialize GUI application"""
        self.root = root
        self.root.title("Klasifikasi Apel - CNN & R-CNN Demo")
        self.root.geometry("1300x850")  # Slightly smaller default size
        self.root.resizable(True, True)
        self.root.minsize(1000, 600)  # More flexible minimum size
        
        # Variables
        self.current_image = None
        self.current_image_path = None
        self.processing = False
        self.pipeline = None
        
        # Flow stage images
        self.flow_images = {
            'original': None,
            'preprocessed': None,
            'detected': None,
            'classified': None,
            'final': None
        }
        
        # Setup GUI
        self._setup_styles()
        self._create_widgets()
        self._initialize_models()
        
    def _setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Button styles
        style.configure('Action.TButton', 
                       font=('Arial', 10, 'bold'),
                       padding=10)
        
        # Label styles
        style.configure('Title.TLabel',
                       font=('Arial', 14, 'bold'),
                       foreground='#2c3e50')
        
        style.configure('Stage.TLabel',
                       font=('Arial', 9),
                       foreground='#34495e',
                       background='#ecf0f1',
                       padding=5)
        
    def _create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=0)  # Flow panel fixed size - won't disappear
        main_frame.rowconfigure(3, weight=1)  # Results panel gets remaining space
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="🍎 Klasifikasi Apel - CNN & R-CNN Demo",
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 10), sticky=tk.W)
        
        # Control buttons
        self._create_control_panel(main_frame)
        
        # Initialization status panel
        self._create_init_status_panel(main_frame)
        
        # Flow display panel
        self._create_flow_panel(main_frame)
        
        # Results panel
        self._create_results_panel(main_frame)
        
        # Status bar
        self._create_status_bar(main_frame)
        
    def _create_control_panel(self, parent):
        """Create control buttons panel"""
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=1, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # Browse button
        self.btn_browse = ttk.Button(control_frame,
                                     text="📁 Browse Image",
                                     style='Action.TButton',
                                     command=self.browse_image)
        self.btn_browse.pack(side=tk.LEFT, padx=5)
        
        # Process button
        self.btn_process = ttk.Button(control_frame,
                                      text="▶️ Process",
                                      style='Action.TButton',
                                      command=self.process_image,
                                      state=tk.DISABLED)
        self.btn_process.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        self.btn_clear = ttk.Button(control_frame,
                                    text="🗑️ Clear",
                                    style='Action.TButton',
                                    command=self.clear_all)
        self.btn_clear.pack(side=tk.LEFT, padx=5)
        
        # Progress indicator
        self.progress = ttk.Progressbar(control_frame,
                                       mode='indeterminate',
                                       length=200)
        self.progress.pack(side=tk.LEFT, padx=20)
    
    def _create_init_status_panel(self, parent):
        """Create initialization status panel"""
        init_frame = ttk.LabelFrame(parent, text="Model Status", padding="10")
        init_frame.grid(row=1, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        init_frame.grid_remove()  # Hide initially
        
        # Store reference for showing/hiding
        self.init_frame = init_frame
        
        # Create grid layout for better responsiveness
        init_frame.columnconfigure(1, weight=1)
        
        # CNN Status
        ttk.Label(init_frame, text="CNN Classifier:", width=15).grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.cnn_status = ttk.Label(init_frame, text="⏳ Loading...", foreground='orange')
        self.cnn_status.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        # R-CNN Status  
        ttk.Label(init_frame, text="R-CNN Detector:", width=15).grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.rcnn_status = ttk.Label(init_frame, text="⏳ Waiting...", foreground='gray')
        self.rcnn_status.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Overall Status
        ttk.Label(init_frame, text="System Status:", width=15).grid(row=2, column=0, sticky=tk.W, padx=(0, 5))
        self.overall_status = ttk.Label(init_frame, text="⏳ Initializing...", foreground='orange')
        self.overall_status.grid(row=2, column=1, sticky=tk.W, pady=2)
        
    def _create_flow_panel(self, parent):
        """Create flow display panel (5 stages)"""
        flow_frame = ttk.LabelFrame(parent, text="Flow Pemrosesan", padding="10")
        flow_frame.grid(row=2, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # Simple grid layout - 5 columns for stages
        for i in range(5):
            flow_frame.columnconfigure(i, weight=1, minsize=150)
        
        flow_frame.rowconfigure(0, weight=1, minsize=180)
        
        # Stage names
        stages = [
            ('original', 'Gambar Asli'),
            ('preprocessed', 'Preprocessing'),
            ('detected', 'Deteksi R-CNN'),
            ('classified', 'Klasifikasi CNN'),
            ('final', 'Hasil Akhir')
        ]
        
        self.flow_labels = {}
        self.flow_image_labels = {}
        
        for i, (stage_id, stage_name) in enumerate(stages):
            # Stage container
            stage_container = ttk.Frame(flow_frame)
            stage_container.grid(row=0, column=i, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
            stage_container.columnconfigure(0, weight=1)
            stage_container.rowconfigure(1, weight=1)
            
            # Stage name label
            name_label = ttk.Label(stage_container,
                                  text=stage_name,
                                  style='Stage.TLabel',
                                  anchor=tk.CENTER,
                                  wraplength=130)
            name_label.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
            
            # Image display - proper size
            img_label = tk.Label(stage_container,
                                text="Belum ada\ngambar",
                                relief=tk.SUNKEN,
                                anchor=tk.CENTER,
                                background='#f0f0f0',
                                width=18,   # Bigger width
                                height=10,  # Bigger height
                                font=('Arial', 9))
            img_label.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
            
            self.flow_labels[stage_id] = name_label
            self.flow_image_labels[stage_id] = img_label
        
    def _create_results_panel(self, parent):
        """Create results display panel"""
        results_frame = ttk.LabelFrame(parent, text="Hasil Deteksi & Klasifikasi", padding="10")
        results_frame.grid(row=3, column=0, pady=10, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid
        results_frame.columnconfigure(0, weight=2)
        results_frame.columnconfigure(1, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Left: Final image display
        image_container = ttk.Frame(results_frame)
        image_container.grid(row=0, column=0, padx=(0, 10), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.result_image_label = tk.Label(image_container,
                                          text="Hasil akan ditampilkan di sini",
                                          relief=tk.SUNKEN,
                                          anchor=tk.CENTER,
                                          background='#ecf0f1',
                                          font=('Arial', 10))
        self.result_image_label.pack(fill=tk.BOTH, expand=True)
        
        # Right: Detection details
        details_container = ttk.Frame(results_frame)
        details_container.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        details_label = ttk.Label(details_container,
                                 text="Detail Hasil:",
                                 font=('Arial', 11, 'bold'))
        details_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Apple statistics panel
        stats_frame = ttk.LabelFrame(details_container, text="Statistik Apel", padding="5")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Create statistics labels
        self.stats_fresh = ttk.Label(stats_frame, text="Segar: 0", foreground='#27ae60', font=('Arial', 9, 'bold'))
        self.stats_fresh.pack(anchor=tk.W)
        
        self.stats_rotten = ttk.Label(stats_frame, text="Busuk: 0", foreground='#e74c3c', font=('Arial', 9, 'bold'))
        self.stats_rotten.pack(anchor=tk.W)
        
        self.stats_total = ttk.Label(stats_frame, text="Total: 0", foreground='#2c3e50', font=('Arial', 9, 'bold'))
        self.stats_total.pack(anchor=tk.W)
        
        # Scrollable text widget for results
        text_frame = ttk.Frame(details_container)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.result_text = tk.Text(text_frame,
                                   wrap=tk.WORD,
                                   font=('Courier', 9),
                                   yscrollcommand=scrollbar.set,
                                   state=tk.DISABLED)
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.result_text.yview)
        
        # Configure text tags for colors
        self.result_text.tag_configure('fresh', foreground='#27ae60', font=('Courier', 9, 'bold'))
        self.result_text.tag_configure('rotten', foreground='#e74c3c', font=('Courier', 9, 'bold'))
        self.result_text.tag_configure('header', font=('Courier', 10, 'bold'))
        
    def _create_status_bar(self, parent):
        """Create status bar"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=4, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        
        self.status_label = tk.Label(status_frame,
                                    text="Ready",
                                    relief=tk.SUNKEN,
                                    anchor=tk.W,
                                    background='#f0f0f0')
        self.status_label.pack(fill=tk.X)
        
    def _initialize_models(self):
        """Initialize detector and classifier models"""
        self.update_status("Initializing models...")
        
        # Show initialization panel
        self.init_frame.grid()
        
        def init_thread():
            try:
                # Get project root (go up two levels from src/gui/)
                project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
                model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')
                
                print(f"[DEBUG] Project root: {project_root}")
                print(f"[DEBUG] Model path: {model_path}")
                print(f"[DEBUG] Model exists: {os.path.exists(model_path)}")
                
                # Check if model file exists
                if not os.path.exists(model_path):
                    error_msg = f"Model file not found at: {model_path}"
                    print(f"[ERROR] {error_msg}")
                    self.root.after(0, lambda: self._update_init_status("cnn", "❌ Model file not found"))
                    self.root.after(0, lambda: self._update_init_status("overall", "❌ Initialization failed"))
                    self.root.after(0, lambda: self.update_status("ERROR: Model file not found!"))
                    self.root.after(0, lambda: messagebox.showerror("Model Error", 
                        f"{error_msg}\n\nPlease ensure the model is trained first.\nRun: python main.py train"))
                    return
                
                # Step 1: Initialize classifier first (faster)
                print("[INFO] Initializing classifier...")
                self.root.after(0, lambda: self._update_init_status("cnn", "⏳ Loading..."))
                self.root.after(0, lambda: self.update_status("Loading CNN classifier..."))
                
                classifier = AppleClassifier(model_path)
                print("[SUCCESS] Classifier initialized!")
                self.root.after(0, lambda: self._update_init_status("cnn", "✅ Ready"))
                
                # Step 2: Initialize detector (slower - downloads from TensorFlow Hub)
                print("[INFO] Initializing detector (this may take 30-60 seconds for first time)...")
                self.root.after(0, lambda: self._update_init_status("rcnn", "⏳ Downloading... (30-60s)"))
                self.root.after(0, lambda: self.update_status("Loading R-CNN detector (downloading model...)"))
                
                # Use new AppleDetector dengan fallback system
                from src.core.model_config import DEFAULT_MODEL_CONFIG
                detector = AppleDetector(model_config=DEFAULT_MODEL_CONFIG, enable_fallbacks=True)
                print("[SUCCESS] Detector initialized!")
                
                # Show recovery information jika menggunakan fallback
                if hasattr(detector, 'model_source') and detector.model_source != 'tfhub_primary':
                    recovery_info = f"Using {detector.model_source} ({detector.model_type})"
                    self.root.after(0, lambda: self._update_init_status("rcnn", f"✅ {recovery_info}"))
                    
                    # Show recovery notification
                    if detector.model_source == 'classification_fallback':
                        self.root.after(0, lambda: messagebox.showinfo(
                            "Recovery Mode", 
                            "Object detection model unavailable.\nUsing classification-only mode.\n\nFunctionality will be limited but operational."
                        ))
                else:
                    self.root.after(0, lambda: self._update_init_status("rcnn", "✅ Ready"))
                
                # Step 3: Create pipeline
                print("[INFO] Creating pipeline...")
                self.root.after(0, lambda: self.update_status("Creating processing pipeline..."))
                self.pipeline = ProcessingPipeline(detector, classifier)
                
                print("[SUCCESS] Pipeline created successfully!")
                self.root.after(0, lambda: self._update_init_status("overall", "✅ Ready to process!"))
                self.root.after(0, lambda: self.update_status("✅ Models loaded successfully! Ready to process images."))
                
                # Hide initialization panel after 3 seconds
                self.root.after(3000, lambda: self.init_frame.grid_remove())
                
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                error_msg = f"Error initializing models: {str(e)}"
                
                print(f"[ERROR] {error_msg}")
                print(f"[ERROR] Full traceback:\n{error_details}")
                
                # Update status indicators
                self.root.after(0, lambda: self._update_init_status("overall", "❌ Failed"))
                if "classifier" in str(e).lower() or "model" in str(e).lower():
                    self.root.after(0, lambda: self._update_init_status("cnn", "❌ Failed"))
                if "detector" in str(e).lower() or "tensorflow" in str(e).lower():
                    self.root.after(0, lambda: self._update_init_status("rcnn", "❌ Failed"))
                
                # Show user-friendly error message
                if "No module named" in str(e):
                    user_msg = f"Missing dependency: {str(e)}\n\nPlease run: python main.py setup"
                elif "FreshApple_model.h5" in str(e):
                    user_msg = f"Model file issue: {str(e)}\n\nPlease run: python main.py train"
                elif "tensorflow" in str(e).lower() or "tfhub" in str(e).lower():
                    # Enhanced TensorFlow Hub error handling
                    if "corrupted" in str(e).lower() or "saved_model" in str(e).lower():
                        user_msg = f"""TensorFlow Hub Model Error

The model cache appears to be corrupted. The system attempted automatic recovery but failed.

Error: {str(e)}

Solutions:
1. Clear TensorFlow Hub cache manually
2. Check internet connection
3. Restart the application

The system will try fallback options automatically."""
                    elif "network" in str(e).lower() or "connection" in str(e).lower():
                        user_msg = f"""Network Connection Error

Cannot download model from TensorFlow Hub.

Error: {str(e)}

Solutions:
1. Check internet connection
2. Try using VPN if behind firewall
3. Use local model if available
4. Try again later

The system will attempt fallback options."""
                    else:
                        user_msg = f"""TensorFlow Hub Error

Error: {str(e)}

The system attempted multiple recovery methods:
- Primary TensorFlow Hub model
- Alternative model URLs
- Local model fallback
- Classification-only mode

All recovery attempts failed. Please check the console for detailed recovery logs."""
                else:
                    user_msg = f"Initialization error: {str(e)}\n\nCheck console for details."
                
                self.root.after(0, lambda: self.update_status(f"❌ Initialization failed: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Initialization Error", user_msg))
        
        # Start initialization in background thread
        thread = threading.Thread(target=init_thread, daemon=True)
        thread.start()
    
    def _update_init_status(self, component, status):
        """Update initialization status for specific component"""
        if component == "cnn":
            self.cnn_status.config(text=status)
            if "✅" in status:
                self.cnn_status.config(foreground='green')
            elif "❌" in status:
                self.cnn_status.config(foreground='red')
            else:
                self.cnn_status.config(foreground='orange')
        elif component == "rcnn":
            self.rcnn_status.config(text=status)
            if "✅" in status:
                self.rcnn_status.config(foreground='green')
            elif "❌" in status:
                self.rcnn_status.config(foreground='red')
            else:
                self.rcnn_status.config(foreground='orange')
        elif component == "overall":
            self.overall_status.config(text=status)
            if "✅" in status:
                self.overall_status.config(foreground='green')
            elif "❌" in status:
                self.overall_status.config(foreground='red')
            else:
                self.overall_status.config(foreground='orange')

    
    def browse_image(self):
        """Browse and load image file"""
        filetypes = (
            ('Image files', '*.jpg *.jpeg *.png'),
            ('All files', '*.*')
        )
        
        filename = filedialog.askopenfilename(
            title='Select an image',
            filetypes=filetypes
        )
        
        if filename:
            self.load_image(filename)
    
    def load_image(self, filepath):
        """Load and display image"""
        try:
            # Validate file
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            # Load image
            image = cv2.imread(filepath)
            if image is None:
                raise ValueError("Failed to load image. Invalid format?")
            
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Store
            self.current_image = image_rgb
            self.current_image_path = filepath
            
            # Display in original stage
            self.display_flow_stage('original', image_rgb)
            
            # Enable process button
            self.btn_process.config(state=tk.NORMAL)
            
            # Update status
            filename = os.path.basename(filepath)
            self.update_status(f"Loaded: {filename} ({image_rgb.shape[1]}x{image_rgb.shape[0]})")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
            self.update_status("Error loading image")
    
    def process_image(self):
        """Process image through pipeline"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first!")
            return
        
        if self.pipeline is None:
            messagebox.showerror("Error", 
                "Models not initialized yet!\n\n" +
                "Possible causes:\n" +
                "• Models are still loading (wait a moment)\n" +
                "• Model file missing (run: python main.py train)\n" +
                "• Dependencies missing (run: python main.py setup)\n\n" +
                "Check the status bar and console for details.")
            return
        
        if self.processing:
            return
        
        # Disable buttons
        self.processing = True
        self.btn_browse.config(state=tk.DISABLED)
        self.btn_process.config(state=tk.DISABLED)
        self.btn_clear.config(state=tk.DISABLED)
        
        # Start progress
        self.progress.start(10)
        
        # Clear previous results
        self.clear_flow_stages()
        self.clear_results()
        
        # Process in background thread
        thread = threading.Thread(target=self._process_thread, daemon=True)
        thread.start()
    
    def _process_thread(self):
        """Background thread for image processing"""
        try:
            image = self.current_image.copy()
            
            # Stage 1: Original
            self.root.after(0, lambda: self.update_status("Stage 1/5: Loading original image..."))
            self.root.after(0, lambda: self.display_flow_stage('original', image))
            
            # Stage 2: Preprocessing
            self.root.after(0, lambda: self.update_status("Stage 2/5: Preprocessing..."))
            preprocessed = self._preprocess_for_display(image)
            self.root.after(0, lambda: self.display_flow_stage('preprocessed', preprocessed))
            
            # Stage 3: Detection
            self.root.after(0, lambda: self.update_status("Stage 3/5: Detecting apples with R-CNN..."))
            detections = self.pipeline.detector.detect(image)
            detected_img = self._draw_detection_boxes(image.copy(), detections)
            self.root.after(0, lambda: self.display_flow_stage('detected', detected_img))
            
            # Stage 4: Classification
            self.root.after(0, lambda: self.update_status("Stage 4/5: Classifying with CNN..."))
            # Process through full pipeline
            annotated_image, results = self.pipeline.process(image)
            
            # For classification stage, show crops being classified
            classified_img = self._draw_classification_preview(image.copy(), results)
            self.root.after(0, lambda: self.display_flow_stage('classified', classified_img))
            
            # Stage 5: Final result
            self.root.after(0, lambda: self.update_status("Stage 5/5: Combining results..."))
            self.root.after(0, lambda: self.display_flow_stage('final', annotated_image))
            
            # Display final results
            self.root.after(0, lambda: self.display_final_results(annotated_image, results))
            
            # Update status
            num_detections = len(results)
            self.root.after(0, lambda: self.update_status(
                f"Processing complete! Found {num_detections} apple(s)"))
            
        except Exception as e:
            error_msg = f"Error during processing: {str(e)}"
            self.root.after(0, lambda: self.update_status(error_msg))
            self.root.after(0, lambda: messagebox.showerror("Processing Error", error_msg))
        
        finally:
            # Re-enable buttons
            self.root.after(0, self._finish_processing)
    
    def _finish_processing(self):
        """Finish processing and re-enable controls"""
        self.processing = False
        self.progress.stop()
        self.btn_browse.config(state=tk.NORMAL)
        self.btn_process.config(state=tk.NORMAL)
        self.btn_clear.config(state=tk.NORMAL)
    
    def _preprocess_for_display(self, image):
        """Create preprocessed version for display"""
        # Simple resize for visualization
        h, w = image.shape[:2]
        max_dim = 640
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            new_w = int(w * scale)
            new_h = int(h * scale)
            resized = cv2.resize(image, (new_w, new_h))
            return resized
        return image.copy()
    
    def _draw_detection_boxes(self, image, detections):
        """Draw detection bounding boxes (yellow)"""
        for det in detections:
            x1, y1, x2, y2 = det['bbox_pixels']
            cv2.rectangle(image, (x1, y1), (x2, y2), (255, 255, 0), 2)
            
            # Add confidence
            conf_text = f"{det['confidence']:.2f}"
            cv2.putText(image, conf_text, (x1, y1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
        
        return image
    
    def _draw_classification_preview(self, image, results):
        """Draw classification results preview"""
        for result in results:
            x1, y1, x2, y2 = result['bbox_pixels']
            
            # Color based on class
            if result['class'] == 'fresh':
                color = (0, 255, 0)  # Green
                label = "FRESH"
            else:
                color = (255, 0, 0)  # Red
                label = "ROTTEN"
            
            # Draw box
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # Add label
            cv2.putText(image, label, (x1, y1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return image
    
    def display_flow_stage(self, stage_id, image):
        """Display image in flow stage"""
        if image is None:
            return
        
        # Resize for display (bigger size for better visibility)
        display_size = (140, 140)  # Bigger thumbnails
        h, w = image.shape[:2]
        
        # Maintain aspect ratio
        aspect = w / h
        if aspect > 1:
            new_w = display_size[0]
            new_h = int(new_w / aspect)
        else:
            new_h = display_size[1]
            new_w = int(new_h * aspect)
        
        # Ensure minimum size
        new_w = max(new_w, 80)
        new_h = max(new_h, 80)
        
        resized = cv2.resize(image, (new_w, new_h))
        
        # Convert to PIL Image
        pil_image = Image.fromarray(resized)
        photo = ImageTk.PhotoImage(pil_image)
        
        # Update label
        self.flow_image_labels[stage_id].config(image=photo, text="")
        self.flow_image_labels[stage_id].image = photo  # Keep reference
        
        # Store
        self.flow_images[stage_id] = image
    
    def display_final_results(self, annotated_image, results):
        """Display final annotated image and results text"""
        # Display image
        display_size = (600, 600)
        h, w = annotated_image.shape[:2]
        
        # Maintain aspect ratio
        aspect = w / h
        if aspect > 1:
            new_w = display_size[0]
            new_h = int(new_w / aspect)
        else:
            new_h = display_size[1]
            new_w = int(new_h * aspect)
        
        resized = cv2.resize(annotated_image, (new_w, new_h))
        pil_image = Image.fromarray(resized)
        photo = ImageTk.PhotoImage(pil_image)
        
        self.result_image_label.config(image=photo)
        self.result_image_label.image = photo
        
        # Display results text
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        # Header
        self.result_text.insert(tk.END, "=" * 40 + "\n", 'header')
        self.result_text.insert(tk.END, f"Total Detections: {len(results)}\n", 'header')
        self.result_text.insert(tk.END, "=" * 40 + "\n\n", 'header')
        
        # Individual results
        for i, result in enumerate(results, 1):
            class_name = result['class'].upper()
            tag = 'fresh' if result['class'] == 'fresh' else 'rotten'
            
            self.result_text.insert(tk.END, f"Apple {i}: ", 'header')
            self.result_text.insert(tk.END, f"{class_name}\n", tag)
            
            self.result_text.insert(tk.END, f"  Detection Confidence: ")
            self.result_text.insert(tk.END, f"{result['confidence_detection']:.1%}\n")
            
            self.result_text.insert(tk.END, f"  Classification Confidence: ")
            self.result_text.insert(tk.END, f"{result['confidence_classification']:.1%}\n")
            
            x1, y1, x2, y2 = result['bbox_pixels']
            self.result_text.insert(tk.END, f"  Location: ({x1}, {y1}) to ({x2}, {y2})\n\n")
        
        self.result_text.config(state=tk.DISABLED)
        
        # Update statistics
        self._update_apple_statistics(results)
    
    def _update_apple_statistics(self, results):
        """Update apple statistics display"""
        fresh_count = sum(1 for result in results if result['class'] == 'fresh')
        rotten_count = sum(1 for result in results if result['class'] == 'rotten')
        total_count = len(results)
        
        self.stats_fresh.config(text=f"Segar: {fresh_count}")
        self.stats_rotten.config(text=f"Busuk: {rotten_count}")
        self.stats_total.config(text=f"Total: {total_count}")
    
    def clear_flow_stages(self):
        """Clear all flow stage displays"""
        for stage_id in self.flow_image_labels:
            if stage_id != 'original':  # Keep original
                self.flow_image_labels[stage_id].config(image='', text='Belum ada\ngambar')
                self.flow_images[stage_id] = None
    
    def clear_results(self):
        """Clear results display"""
        self.result_image_label.config(image='', text='Hasil akan ditampilkan di sini')
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.config(state=tk.DISABLED)
        
        # Reset statistics
        self.stats_fresh.config(text="Segar: 0")
        self.stats_rotten.config(text="Busuk: 0")
        self.stats_total.config(text="Total: 0")
    
    def clear_all(self):
        """Clear everything"""
        self.current_image = None
        self.current_image_path = None
        
        # Clear all displays
        for stage_id in self.flow_image_labels:
            self.flow_image_labels[stage_id].config(image='', text='Belum ada\ngambar')
            self.flow_images[stage_id] = None
        
        self.clear_results()
        
        # Disable process button
        self.btn_process.config(state=tk.DISABLED)
        
        # Update status
        self.update_status("Cleared. Ready for new image.")
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        self.root.update_idletasks()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = AppleDetectionGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
