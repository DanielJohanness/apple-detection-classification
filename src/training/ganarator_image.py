import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt

# ===============================
# Project root & folder train
# ===============================
project_root = r"C:\Users\danie\Documents\Data Kuliah\Semester 5\Semster 5 - Periode 3\Pengelola Citra Digital\uas\ApelSegarDetector"
train_dir = os.path.join(project_root, 'dataset_split', 'train')

# ===============================
# ImageDataGenerator untuk augmentasi
# ===============================
# Catatan: ini adalah tahap pengolahan gambar sebelum training
# - rescale: normalisasi pixel 0-1
# - rotation_range, width/height_shift, zoom_range, horizontal_flip: augmentasi acak
# Tujuannya: memberi variasi gambar agar model lebih robust
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True
)

# ===============================
# Load batch pertama
# ===============================
# flow_from_directory: membaca gambar dari folder, resize ke 224x224, lakukan augmentasi
train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(224,224),
    batch_size=8,
    class_mode='binary'
)

# Ambil batch pertama untuk preview augmentasi
images, labels = next(train_generator)

# ===============================
# Preview augmentasi
# ===============================
# Catatan: gambar di sini sudah diproses (normalisasi + augmentasi), 
# berbeda dari aslinya, digunakan untuk melatih model
plt.figure(figsize=(12,6))
for i in range(8):
    plt.subplot(2,4,i+1)
    plt.imshow(images[i])
    plt.title("Segar" if labels[i]==0 else "Busuk")
    plt.axis('off')
plt.suptitle("Preview Augmentasi Gambar Training")
plt.show()
