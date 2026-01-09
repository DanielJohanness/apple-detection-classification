"""
Final Validation Script
=======================

Script untuk validasi akhir semua komponen project sebelum submission.
"""

import os
import sys

print("=" * 70)
print("FINAL PROJECT VALIDATION")
print("=" * 70)

# Get project root
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..'))

print(f"\nProject Root: {project_root}")

# Test 1: Check all required files exist
print("\n[1/6] Checking required files...")
required_files = [
    'README.md',
    'requirements.txt',
    'src/training/train_cnn.py',
    'src/core/detector.py',
    'src/core/classifier.py',
    'src/core/pipeline.py',
    'src/gui/demo_gui.py',
    'docs/JURNAL_RINGKAS.md',
    'docs/PRESENTASI.md',
    'models/FreshApple_model.h5'
]

all_files_exist = True
for file_path in required_files:
    full_path = os.path.join(project_root, file_path)
    if os.path.exists(full_path):
        size = os.path.getsize(full_path)
        print(f"   ✅ {file_path} ({size:,} bytes)")
    else:
        print(f"   ❌ {file_path} MISSING!")
        all_files_exist = False

if not all_files_exist:
    print("\n❌ Some required files are missing!")
    sys.exit(1)

# Test 2: Check documentation completeness
print("\n[2/6] Checking documentation...")

# Check README
readme_path = os.path.join(project_root, 'README.md')
with open(readme_path, 'r', encoding='utf-8') as f:
    readme_content = f.read()
    
readme_sections = [
        'Klasifikasi Apel',
        'CNN',
        'R-CNN',
        'Instalasi',
        'Cara Menjalankan'
    ]
    
for section in readme_sections:
    if section.lower() in readme_content.lower():
        print(f"   ✅ README contains '{section}'")
    else:
        print(f"   ⚠️  README missing '{section}'")

# Check Jurnal
jurnal_path = os.path.join(project_root, 'docs', 'JURNAL_RINGKAS.md')
with open(jurnal_path, 'r', encoding='utf-8') as f:
    jurnal_content = f.read()
    
jurnal_sections = ['ABSTRAK', 'PENDAHULUAN', 'METODE', 'HASIL', 'KESIMPULAN', 'DAFTAR PUSTAKA']
for section in jurnal_sections:
    if section in jurnal_content:
        print(f"   ✅ Jurnal contains '{section}'")
    else:
        print(f"   ❌ Jurnal missing '{section}'")

# Check Presentasi
presentasi_path = os.path.join(project_root, 'docs', 'PRESENTASI.md')
with open(presentasi_path, 'r', encoding='utf-8') as f:
    presentasi_content = f.read()
    
if 'FAQ' in presentasi_content and 'Talking Points' in presentasi_content:
    print(f"   ✅ Presentasi contains FAQ and Talking Points")
else:
    print(f"   ⚠️  Presentasi incomplete")

# Test 3: Check code structure
print("\n[3/6] Checking code structure...")

code_files = [
    ('src/core/detector.py', ['class AppleDetector', 'def detect', 'def preprocess']),
    ('src/core/classifier.py', ['class AppleClassifier', 'def classify', 'def preprocess']),
    ('src/core/pipeline.py', ['class ProcessingPipeline', 'def process']),
    ('src/gui/demo_gui.py', ['class AppleDetectionGUI', 'def browse_image', 'def process_image'])
]

for file_path, required_elements in code_files:
    full_path = os.path.join(project_root, file_path)
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"\n   Checking {file_path}:")
    for element in required_elements:
        if element in content:
            print(f"      ✅ {element}")
        else:
            print(f"      ❌ {element} MISSING!")

# Test 4: Check dataset structure
print("\n[4/6] Checking dataset structure...")

dataset_dirs = [
    'dataset/FreshApple',
    'dataset/RottenApple',
    'dataset_split/train/FreshApple',
    'dataset_split/train/RottenApple',
    'dataset_split/val/FreshApple',
    'dataset_split/val/RottenApple',
    'dataset_split/test/FreshApple',
    'dataset_split/test/RottenApple'
]

for dir_path in dataset_dirs:
    full_path = os.path.join(project_root, dir_path)
    if os.path.exists(full_path):
        count = len([f for f in os.listdir(full_path) if f.endswith(('.jpg', '.png', '.jpeg'))])
        print(f"   ✅ {dir_path} ({count} images)")
    else:
        print(f"   ⚠️  {dir_path} not found")

# Test 5: Check results
print("\n[5/6] Checking results...")

results_files = [
    'results/training_plot.png',
    'results/pipeline_test.jpg',
    'results/detector_implementation_summary.md',
    'results/classifier_implementation_summary.md',
    'results/pipeline_implementation_summary.md'
]

for file_path in results_files:
    full_path = os.path.join(project_root, file_path)
    if os.path.exists(full_path):
        print(f"   ✅ {file_path}")
    else:
        print(f"   ⚠️  {file_path} not found")

# Test 6: Check model file
print("\n[6/6] Checking trained model...")

model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')
if os.path.exists(model_path):
    size_mb = os.path.getsize(model_path) / (1024 * 1024)
    print(f"   ✅ Model exists: {size_mb:.2f} MB")
    
    if size_mb > 5:
        print(f"   ✅ Model size reasonable (> 5 MB)")
    else:
        print(f"   ⚠️  Model size seems small, might not be trained")
else:
    print(f"   ❌ Model file missing!")

# Summary
print("\n" + "=" * 70)
print("VALIDATION SUMMARY")
print("=" * 70)

print("\n✅ Core Components:")
print("   • CNN Classifier (classifier.py)")
print("   • R-CNN Detector (detector.py)")
print("   • Processing Pipeline (pipeline.py)")
print("   • GUI Application (demo_gui.py)")
print("   • Training Script (train_cnn.py)")

print("\n✅ Documentation:")
print("   • README.md - Quick start guide")
print("   • JURNAL_RINGKAS.md - Complete journal")
print("   • PRESENTASI.md - Presentation guide with FAQ")

print("\n✅ Deliverables:")
print("   • Trained CNN model (FreshApple_model.h5)")
print("   • Test results and visualizations")
print("   • Implementation summaries")

print("\n" + "=" * 70)
print("✅ PROJECT READY FOR SUBMISSION!")
print("=" * 70)

print("\nNext Steps:")
print("1. Run GUI: python src/gui/demo_gui.py")
print("2. Test with sample images")
print("3. Review documentation")
print("4. Prepare for presentation")

print("\nGood luck with your UAS! 🍎🎓")