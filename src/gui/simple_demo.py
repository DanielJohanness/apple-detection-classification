"""
Simple Demo GUI - Klasifikasi Apel dengan CNN saja
==================================================

Aplikasi Tkinter sederhana untuk mendemonstrasikan klasifikasi apel
menggunakan hanya MobileNetV2 CNN (tanpa R-CNN detector).

Cocok untuk demo cepat tanpa perlu download model R-CNN.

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

# Import our classifier module
from core.classifier import AppleClassifier


class SimpleAppleClassifierGUI:
    """
    Simple GUI Application untuk Apple Classification
    
    Features:
    - Browse dan load gambar
    - Klasifikasi dengan CNN MobileNetV2
    - Display hasil dengan confidence score
    - Cepat startup (tanpa R-CNN download)
    """
    
    def __init__(self, root):
        """Initialize GUI application"""
        self.root = root
        self.root.title("Klasifikasi Apel - CNN Demo (Simple)")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Variables
        self.current_image = None
        self.current_image_path = None
        self.classifier = None
        self.processing = False
        
        # Setup GUI
        self._setup_styles()
        self._create_widgets()
        self._initialize_classifier()
        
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
                       font=('Arial', 16, 'bold'),
                       foreground='#2c3e50')
        
        style.configure('Result.TLabel',
                       font=('Arial', 14, 'bold'),
                       padding=10)
        
    def _create_widgets(self):
        """Create all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="🍎 Klasifikasi Apel - CNN Demo",
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 20), sticky=tk.W)
        
        # Control buttons
        self._create_control_panel(main_frame)
        
        # Image display and results
        self._create_display_panel(main_frame)
        
        # Status bar
        self._create_status_bar(main_frame)
        
    def _create_control_panel(self, parent):
        """Create control buttons panel"""
        control_frame = ttk.Frame(parent)
        control_frame.grid(row=1, column=0, pady=20, sticky=(tk.W, tk.E))
        
        # Browse button
        self.btn_browse = ttk.Button(control_frame,
                                     text="📁 Browse Image",
                                     style='Action.TButton',
                                     command=self.browse_image)
        self.btn_browse.pack(side=tk.LEFT, padx=10)
        
        # Classify button
        self.btn_classify = ttk.Button(control_frame,
                                       text="🔍 Classify",
                                       style='Action.TButton',
                                       command=self.classify_image,
                                       state=tk.DISABLED)
        self.btn_classify.pack(side=tk.LEFT, padx=10)
        
        # Clear button
        self.btn_clear = ttk.Button(control_frame,
                                    text="🗑️ Clear",
                                    style='Action.TButton',
                                    command=self.clear_all)
        self.btn_clear.pack(side=tk.LEFT, padx=10)
        
        # Progress indicator
        self.progress = ttk.Progressbar(control_frame,
                                       mode='indeterminate',
                                       length=200)
        self.progress.pack(side=tk.LEFT, padx=20)
        
    def _create_display_panel(self, parent):
        """Create image display and results panel"""
        display_frame = ttk.Frame(parent)
        display_frame.grid(row=2, column=0, pady=20, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid
        display_frame.columnconfigure(0, weight=1)
        display_frame.columnconfigure(1, weight=1)
        display_frame.rowconfigure(0, weight=1)
        
        # Left: Image display
        image_frame = ttk.LabelFrame(display_frame, text="Gambar", padding="10")
        image_frame.grid(row=0, column=0, padx=(0, 10), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.image_label = ttk.Label(image_frame,
                                    text="Pilih gambar untuk diklasifikasi",
                                    relief=tk.SUNKEN,
                                    anchor=tk.CENTER,
                                    background='#ecf0f1')
        self.image_label.pack(fill=tk.BOTH, expand=True)
        
        # Right: Results
        results_frame = ttk.LabelFrame(display_frame, text="Hasil Klasifikasi", padding="10")
        results_frame.grid(row=0, column=1, padx=(10, 0), sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Result display
        self.result_label = ttk.Label(results_frame,
                                     text="Hasil akan ditampilkan di sini",
                                     style='Result.TLabel',
                                     anchor=tk.CENTER,
                                     background='#ecf0f1')
        self.result_label.pack(fill=tk.X, pady=20)
        
        # Confidence display
        self.confidence_label = ttk.Label(results_frame,
                                         text="",
                                         font=('Arial', 12),
                                         anchor=tk.CENTER)
        self.confidence_label.pack(fill=tk.X, pady=10)
        
        # Details text
        details_label = ttk.Label(results_frame,
                                 text="Detail:",
                                 font=('Arial', 10, 'bold'))
        details_label.pack(anchor=tk.W, pady=(20, 5))
        
        # Scrollable text widget for details
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.details_text = tk.Text(text_frame,
                                   wrap=tk.WORD,
                                   font=('Courier', 9),
                                   yscrollcommand=scrollbar.set,
                                   state=tk.DISABLED,
                                   height=8)
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.details_text.yview)
        
    def _create_status_bar(self, parent):
        """Create status bar"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, pady=(20, 0), sticky=(tk.W, tk.E))
        
        self.status_label = ttk.Label(status_frame,
                                     text="Ready",
                                     relief=tk.SUNKEN,
                                     anchor=tk.W)
        self.status_label.pack(fill=tk.X)
        
    def _initialize_classifier(self):
        """Initialize classifier model"""
        self.update_status("Initializing CNN classifier...")
        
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
                    self.root.after(0, lambda: self.update_status("ERROR: Model file not found!"))
                    self.root.after(0, lambda: messagebox.showerror("Model Error", 
                        f"{error_msg}\n\nPlease ensure the model is trained first.\nRun: python main.py train"))
                    return
                
                # Initialize classifier
                print("[INFO] Initializing classifier...")
                self.classifier = AppleClassifier(model_path)
                print("[SUCCESS] Classifier initialized!")
                
                self.root.after(0, lambda: self.update_status("Ready! Load an image to classify."))
                
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                error_msg = f"Error initializing classifier: {str(e)}"
                
                print(f"[ERROR] {error_msg}")
                print(f"[ERROR] Full traceback:\n{error_details}")
                
                # Show user-friendly error message
                if "No module named" in str(e):
                    user_msg = f"Missing dependency: {str(e)}\n\nPlease run: python main.py setup"
                elif "FreshApple_model.h5" in str(e):
                    user_msg = f"Model file issue: {str(e)}\n\nPlease run: python main.py train"
                elif "tensorflow" in str(e).lower():
                    user_msg = f"TensorFlow error: {str(e)}\n\nTry reinstalling: pip install tensorflow"
                else:
                    user_msg = f"Initialization error: {str(e)}\n\nCheck console for details."
                
                self.root.after(0, lambda: self.update_status(f"Initialization failed: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Initialization Error", user_msg))
        
        # Start initialization in background thread
        thread = threading.Thread(target=init_thread, daemon=True)
        thread.start()
    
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
            
            # Display image
            self.display_image(image_rgb)
            
            # Enable classify button
            self.btn_classify.config(state=tk.NORMAL)
            
            # Clear previous results
            self.clear_results()
            
            # Update status
            filename = os.path.basename(filepath)
            self.update_status(f"Loaded: {filename} ({image_rgb.shape[1]}x{image_rgb.shape[0]})")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
            self.update_status("Error loading image")
    
    def display_image(self, image):
        """Display image in the GUI"""
        # Resize for display
        display_size = (350, 350)
        h, w = image.shape[:2]
        
        # Maintain aspect ratio
        aspect = w / h
        if aspect > 1:
            new_w = display_size[0]
            new_h = int(new_w / aspect)
        else:
            new_h = display_size[1]
            new_w = int(new_h * aspect)
        
        resized = cv2.resize(image, (new_w, new_h))
        
        # Convert to PIL Image
        pil_image = Image.fromarray(resized)
        photo = ImageTk.PhotoImage(pil_image)
        
        # Update label
        self.image_label.config(image=photo, text="")
        self.image_label.image = photo  # Keep reference
    
    def classify_image(self):
        """Classify the loaded image"""
        if self.current_image is None:
            messagebox.showwarning("Warning", "Please load an image first!")
            return
        
        if self.classifier is None:
            messagebox.showerror("Error", 
                "Classifier not initialized yet!\n\n" +
                "Possible causes:\n" +
                "• Classifier is still loading (wait a moment)\n" +
                "• Model file missing (run: python main.py train)\n" +
                "• Dependencies missing (run: python main.py setup)\n\n" +
                "Check the status bar and console for details.")
            return
        
        if self.processing:
            return
        
        # Disable buttons
        self.processing = True
        self.btn_browse.config(state=tk.DISABLED)
        self.btn_classify.config(state=tk.DISABLED)
        self.btn_clear.config(state=tk.DISABLED)
        
        # Start progress
        self.progress.start(10)
        
        # Process in background thread
        thread = threading.Thread(target=self._classify_thread, daemon=True)
        thread.start()
    
    def _classify_thread(self):
        """Background thread for classification"""
        try:
            image = self.current_image.copy()
            
            self.root.after(0, lambda: self.update_status("Classifying image..."))
            
            # Classify image
            result = self.classifier.classify(image)
            
            # Display results
            self.root.after(0, lambda: self.display_results(result))
            
            # Update status
            class_name = result['class'].upper()
            confidence = result['confidence']
            self.root.after(0, lambda: self.update_status(
                f"Classification complete: {class_name} ({confidence:.1%})"))
            
        except Exception as e:
            error_msg = f"Error during classification: {str(e)}"
            self.root.after(0, lambda: self.update_status(error_msg))
            self.root.after(0, lambda: messagebox.showerror("Classification Error", error_msg))
        
        finally:
            # Re-enable buttons
            self.root.after(0, self._finish_processing)
    
    def _finish_processing(self):
        """Finish processing and re-enable controls"""
        self.processing = False
        self.progress.stop()
        self.btn_browse.config(state=tk.NORMAL)
        self.btn_classify.config(state=tk.NORMAL)
        self.btn_clear.config(state=tk.NORMAL)
    
    def display_results(self, result):
        """Display classification results"""
        class_name = result['class'].upper()
        confidence = result['confidence']
        
        # Update result label
        if result['class'] == 'fresh':
            self.result_label.config(text=f"🍏 {class_name}", 
                                   foreground='green',
                                   background='#d5f4e6')
        else:
            self.result_label.config(text=f"🍎 {class_name}", 
                                   foreground='red',
                                   background='#ffeaa7')
        
        # Update confidence
        self.confidence_label.config(text=f"Confidence: {confidence:.1%}")
        
        # Update details
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        
        self.details_text.insert(tk.END, "=" * 30 + "\n")
        self.details_text.insert(tk.END, "CLASSIFICATION RESULTS\n")
        self.details_text.insert(tk.END, "=" * 30 + "\n\n")
        
        self.details_text.insert(tk.END, f"Class: {class_name}\n")
        self.details_text.insert(tk.END, f"Confidence: {confidence:.3f} ({confidence:.1%})\n\n")
        
        self.details_text.insert(tk.END, "Model Information:\n")
        self.details_text.insert(tk.END, "- Architecture: MobileNetV2\n")
        self.details_text.insert(tk.END, "- Pre-trained: ImageNet\n")
        self.details_text.insert(tk.END, "- Input size: 224x224\n")
        self.details_text.insert(tk.END, "- Classes: Fresh, Rotten\n\n")
        
        if self.current_image_path:
            filename = os.path.basename(self.current_image_path)
            self.details_text.insert(tk.END, f"Image: {filename}\n")
            h, w = self.current_image.shape[:2]
            self.details_text.insert(tk.END, f"Size: {w}x{h} pixels\n")
        
        self.details_text.config(state=tk.DISABLED)
    
    def clear_results(self):
        """Clear results display"""
        self.result_label.config(text="Hasil akan ditampilkan di sini",
                               foreground='black',
                               background='#ecf0f1')
        self.confidence_label.config(text="")
        
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.config(state=tk.DISABLED)
    
    def clear_all(self):
        """Clear everything"""
        self.current_image = None
        self.current_image_path = None
        
        # Clear image display
        self.image_label.config(image='', text='Pilih gambar untuk diklasifikasi')
        
        # Clear results
        self.clear_results()
        
        # Disable classify button
        self.btn_classify.config(state=tk.DISABLED)
        
        # Update status
        self.update_status("Cleared. Ready for new image.")
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        self.root.update_idletasks()


def main():
    """Main entry point"""
    root = tk.Tk()
    app = SimpleAppleClassifierGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()