"""
================================================================================
SCRIPT TRAINING CNN - KLASIFIKASI APEL SEGAR VS BUSUK
================================================================================
File: train_cnn.py (renamed from train_model.py)

Tujuan: Melatih model CNN untuk mengklasifikasikan gambar apel
        menjadi 2 kategori: Fresh Apple (Segar) dan Rotten Apple (Busuk)

Metode: Transfer Learning menggunakan MobileNetV2 (pre-trained pada ImageNet)

Alur Utama:
1. Persiapan Data (Data Preparation)
2. Augmentasi Data (Data Augmentation)
3. Membangun Model CNN (Model Building)
4. Training Model (Model Training)
5. Evaluasi & Visualisasi (Evaluation & Visualization)
6. Menyimpan Model (Model Saving)

Note: Script ini fokus pada training CNN classifier.
      Untuk deteksi objek, lihat detector.py (R-CNN).
================================================================================
"""

import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.optimizers import Adam
import matplotlib.pyplot as plt

# ===============================
# TAHAP 1: PERSIAPAN PATH & DATASET
# ===============================
"""
Penjelasan:
- Menentukan lokasi folder dataset yang sudah dibagi (train, validation, test)
- Menggunakan path relatif agar script dapat dijalankan dari mana saja
- Memvalidasi keberadaan folder dataset sebelum proses training
"""

# Mendapatkan path absolut dari folder script ini
script_dir = os.path.dirname(os.path.abspath(__file__))  # folder 'src/training'
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))  # folder project utama

# Menentukan path untuk setiap split dataset
train_dir = os.path.join(project_root, 'dataset_split', 'train')  # Data training (70%)
val_dir   = os.path.join(project_root, 'dataset_split', 'val')    # Data validasi (15%)
test_dir  = os.path.join(project_root, 'dataset_split', 'test')   # Data testing (15%)

# Validasi: Pastikan semua folder dataset ada
for path in [train_dir, val_dir, test_dir]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset tidak ditemukan: {path}")

# ===============================
# TAHAP 2: AUGMENTASI DATA (DATA AUGMENTATION)
# ===============================
"""
Penjelasan Augmentasi Data:
Augmentasi adalah teknik untuk memperbanyak variasi data training dengan
melakukan transformasi pada gambar asli. Tujuannya:
1. Mencegah overfitting (model terlalu hafal data training)
2. Meningkatkan generalisasi model
3. Membuat model lebih robust terhadap variasi gambar

Transformasi yang diterapkan pada DATA TRAINING:
- rescale=1./255          : Normalisasi pixel dari [0,255] menjadi [0,1]
- rotation_range=20       : Rotasi acak hingga 20 derajat
- width_shift_range=0.1   : Geser horizontal hingga 10% lebar gambar
- height_shift_range=0.1  : Geser vertikal hingga 10% tinggi gambar
- zoom_range=0.1          : Zoom in/out hingga 10%
- horizontal_flip=True    : Flip horizontal (cermin kiri-kanan)

PENTING: Data validasi dan test HANYA di-rescale (tidak di-augmentasi)
karena kita ingin mengevaluasi performa model pada data asli.
"""

# Generator untuk data TRAINING (dengan augmentasi)
train_datagen = ImageDataGenerator(
    rescale=1./255,              # Normalisasi: ubah nilai pixel [0-255] → [0-1]
    rotation_range=20,           # Rotasi acak ±20 derajat
    width_shift_range=0.1,       # Geser horizontal ±10%
    height_shift_range=0.1,      # Geser vertikal ±10%
    zoom_range=0.1,              # Zoom ±10%
    horizontal_flip=True         # Flip horizontal (mirror)
)

# Generator untuk data VALIDASI (hanya normalisasi, tanpa augmentasi)
val_datagen = ImageDataGenerator(rescale=1./255)

# Generator untuk data TESTING (hanya normalisasi, tanpa augmentasi)
test_datagen = ImageDataGenerator(rescale=1./255)

# ===============================
# TAHAP 3: LOAD DATASET DARI FOLDER
# ===============================
"""
Penjelasan flow_from_directory:
- Membaca gambar dari struktur folder (setiap subfolder = 1 kelas)
- target_size=(224,224) : Resize semua gambar ke ukuran 224x224 pixel
                          (sesuai input size MobileNetV2)
- batch_size=32         : Memproses 32 gambar sekaligus per iterasi
- class_mode='binary'   : Klasifikasi 2 kelas (Fresh vs Rotten)
- shuffle=False         : Untuk test_generator, jangan acak urutan data
                          agar hasil evaluasi konsisten
"""

# Load data training dengan augmentasi
train_generator = train_datagen.flow_from_directory(
    train_dir, 
    target_size=(224, 224),  # Resize ke 224x224 (input MobileNetV2)
    batch_size=32,           # Proses 32 gambar per batch
    class_mode='binary'      # Binary classification (2 kelas)
)

# Load data validasi (tanpa augmentasi)
val_generator = val_datagen.flow_from_directory(
    val_dir, 
    target_size=(224, 224), 
    batch_size=32, 
    class_mode='binary'
)

# Load data testing (tanpa augmentasi, tanpa shuffle)
test_generator = test_datagen.flow_from_directory(
    test_dir, 
    target_size=(224, 224), 
    batch_size=32, 
    class_mode='binary', 
    shuffle=False  # Jangan acak urutan untuk evaluasi yang konsisten
)

# ===============================
# TAHAP 4: MEMBANGUN MODEL (TRANSFER LEARNING)
# ===============================
"""
Penjelasan Transfer Learning:
Transfer Learning adalah teknik menggunakan model yang sudah dilatih pada
dataset besar (ImageNet - 1.4 juta gambar, 1000 kelas) sebagai base model.
Keuntungan:
1. Tidak perlu training dari nol (lebih cepat)
2. Memanfaatkan fitur yang sudah dipelajari (edges, textures, patterns)
3. Cocok untuk dataset kecil

Arsitektur Model:
┌─────────────────────────────────┐
│  Input: Gambar 224x224x3 (RGB)  │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│  MobileNetV2 (Pre-trained)      │ ← Base Model (Frozen/Tidak dilatih)
│  - Ekstraksi fitur dari gambar  │   Sudah belajar dari ImageNet
│  - Output: Feature maps         │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│  GlobalAveragePooling2D         │ ← Mengubah feature maps menjadi vektor 1D
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│  Dense(128, relu)               │ ← Hidden layer untuk pembelajaran
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│  Dense(1, sigmoid)              │ ← Output layer: probabilitas [0,1]
│  Output: 0 = Rotten, 1 = Fresh  │   0-0.5 = Rotten, 0.5-1 = Fresh
└─────────────────────────────────┘
"""

# Load MobileNetV2 sebagai base model
base_model = MobileNetV2(
    weights='imagenet',        # Gunakan bobot pre-trained dari ImageNet
    include_top=False,         # Buang layer klasifikasi asli (1000 kelas)
    input_shape=(224, 224, 3)  # Input: gambar RGB 224x224
)

# Freeze base model (tidak dilatih ulang)
# Alasan: Fitur yang sudah dipelajari dari ImageNet sudah bagus
base_model.trainable = False

# Bangun model lengkap dengan menambahkan layer custom
model = Sequential([
    base_model,                          # Layer 1: MobileNetV2 (feature extractor)
    GlobalAveragePooling2D(),            # Layer 2: Pooling (feature maps → vector)
    Dense(128, activation='relu'),       # Layer 3: Hidden layer (128 neuron)
    Dense(1, activation='sigmoid')       # Layer 4: Output layer (binary: 0 atau 1)
])

# ===============================
# TAHAP 5: KOMPILASI MODEL
# ===============================
"""
Penjelasan Kompilasi:
- optimizer=Adam(lr=0.0001) : Algoritma optimasi untuk update bobot
                              Learning rate kecil (0.0001) untuk training stabil
- loss='binary_crossentropy': Fungsi loss untuk klasifikasi binary
                              Mengukur seberapa jauh prediksi dari label asli
- metrics=['accuracy']      : Metrik evaluasi (akurasi = % prediksi benar)
"""
model.compile(
    optimizer=Adam(learning_rate=0.0001),  # Adam optimizer dengan lr=0.0001
    loss='binary_crossentropy',            # Loss function untuk binary classification
    metrics=['accuracy']                   # Metrik: akurasi
)

# Tampilkan ringkasan arsitektur model
print("\n" + "="*70)
print("RINGKASAN ARSITEKTUR MODEL")
print("="*70)
model.summary()
print("="*70 + "\n")

# ===============================
# TAHAP 6: TRAINING MODEL
# ===============================
"""
Penjelasan Training:
- model.fit()           : Melatih model dengan data training
- train_generator       : Data training (dengan augmentasi)
- validation_data       : Data validasi untuk monitoring overfitting
- epochs=15             : Jumlah iterasi penuh melalui seluruh data training

Proses per epoch:
1. Model melihat semua data training (dalam batch 32 gambar)
2. Menghitung loss dan update bobot
3. Evaluasi pada data validasi (tanpa update bobot)
4. Catat akurasi & loss untuk training dan validasi

Output: history object berisi riwayat training (loss, accuracy per epoch)
"""
print("🚀 MEMULAI TRAINING MODEL...")
print("="*70)
history = model.fit(
    train_generator,              # Data training
    validation_data=val_generator, # Data validasi
    epochs=15                     # Training selama 15 epoch
)
print("="*70)
print("✅ TRAINING SELESAI!\n")

# ===============================
# TAHAP 7: PERSIAPAN FOLDER OUTPUT
# ===============================
"""
Penjelasan:
Membuat folder untuk menyimpan hasil training:
- models/  : Menyimpan model terlatih (.h5 file)
- results/ : Menyimpan grafik visualisasi training
"""
models_dir = os.path.join(project_root, 'models')
results_dir = os.path.join(project_root, 'results')
os.makedirs(models_dir, exist_ok=True)   # Buat folder jika belum ada
os.makedirs(results_dir, exist_ok=True)  # exist_ok=True: tidak error jika sudah ada

# ===============================
# TAHAP 8: MENYIMPAN MODEL
# ===============================
"""
Penjelasan:
Model yang sudah dilatih disimpan dalam format .h5 (HDF5)
File ini berisi:
1. Arsitektur model (layer, koneksi)
2. Bobot/weights yang sudah dilatih
3. Konfigurasi optimizer

Model ini dapat di-load kembali untuk prediksi tanpa perlu training ulang.
"""
model_path = os.path.join(models_dir, 'FreshApple_model.h5')
model.save(model_path)
print(f"✅ Model tersimpan di '{model_path}'")

# ===============================
# TAHAP 9: VISUALISASI HASIL TRAINING
# ===============================
"""
Penjelasan Visualisasi:
Membuat 2 grafik untuk menganalisis proses training:

1. GRAFIK AKURASI (Accuracy):
   - Training Accuracy   : Akurasi pada data training
   - Validation Accuracy : Akurasi pada data validasi
   
   Interpretasi:
   - Jika train_acc >> val_acc → OVERFITTING (model terlalu hafal data training)
   - Jika train_acc ≈ val_acc  → GOOD FIT (model generalisasi dengan baik)
   - Jika keduanya rendah     → UNDERFITTING (model belum belajar dengan baik)

2. GRAFIK LOSS:
   - Training Loss   : Error pada data training
   - Validation Loss : Error pada data validasi
   
   Interpretasi:
   - Loss menurun → Model belajar dengan baik
   - Val_loss naik setelah turun → Mulai overfitting
   - Loss stabil → Model sudah konvergen (tidak belajar lagi)
"""

# Membuat figure dengan 2 subplot (1 baris, 2 kolom)
plt.figure(figsize=(12, 5))

# Subplot 1: Grafik Akurasi
plt.subplot(1, 2, 1)  # Posisi: baris 1, kolom 2, plot ke-1
plt.plot(history.history['accuracy'], label='Training Accuracy', marker='o')
plt.plot(history.history['val_accuracy'], label='Validation Accuracy', marker='s')
plt.title("Akurasi Training vs Validation", fontsize=14, fontweight='bold')
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.grid(True, alpha=0.3)

# Subplot 2: Grafik Loss
plt.subplot(1, 2, 2)  # Posisi: baris 1, kolom 2, plot ke-2
plt.plot(history.history['loss'], label='Training Loss', marker='o')
plt.plot(history.history['val_loss'], label='Validation Loss', marker='s')
plt.title("Loss Training vs Validation", fontsize=14, fontweight='bold')
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.legend()
plt.grid(True, alpha=0.3)

# Simpan grafik sebagai file PNG
plot_path = os.path.join(results_dir, 'training_plot.png')
plt.tight_layout()  # Atur spacing agar tidak overlap
plt.savefig(plot_path, dpi=300, bbox_inches='tight')  # Simpan dengan resolusi tinggi
plt.show(block=False)
plt.pause(3)   # tampil 3 detik
plt.close()
print(f"✅ Grafik akurasi & loss tersimpan di '{plot_path}'")

# ===============================
# RINGKASAN HASIL TRAINING
# ===============================
"""
Menampilkan ringkasan performa model pada epoch terakhir
"""
print("\n" + "="*70)
print("RINGKASAN HASIL TRAINING")
print("="*70)
print(f"Training Accuracy   : {history.history['accuracy'][-1]:.4f} ({history.history['accuracy'][-1]*100:.2f}%)")
print(f"Validation Accuracy : {history.history['val_accuracy'][-1]:.4f} ({history.history['val_accuracy'][-1]*100:.2f}%)")
print(f"Training Loss       : {history.history['loss'][-1]:.4f}")
print(f"Validation Loss     : {history.history['val_loss'][-1]:.4f}")
print("="*70)
print("\n🎉 PROSES TRAINING SELESAI!")
print("📁 Model tersimpan di folder 'models/'")
print("📊 Grafik tersimpan di folder 'results/'")
print("="*70)
