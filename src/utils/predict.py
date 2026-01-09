import numpy as np
import os
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

# ===============================
# Path relatif dari skrip
# ===============================
script_dir = os.path.dirname(os.path.abspath(__file__))  # folder skrip ini
project_root = os.path.abspath(os.path.join(script_dir, '..'))  # folder project

# Path model & gambar
model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')

img_path   = os.path.join(project_root, 'dataset_split', 'test', 'freshApple', 'freshApple (811).png')
# img_path   = os.path.join(project_root, 'dataset_split', 'test', 'rottenApple', 'rottenApple (7).jpg')

# Pastikan file ada
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model tidak ditemukan: {model_path}")
if not os.path.exists(img_path):
    raise FileNotFoundError(f"Gambar tidak ditemukan: {img_path}")

# ===============================
# Load model
# ===============================
model = load_model(model_path)

# ===============================
# Load & preprocess gambar
# ===============================
img = image.load_img(img_path, target_size=(224,224))
x = image.img_to_array(img) / 255.0
x = np.expand_dims(x, axis=0)

# ===============================
# Prediksi
# ===============================
pred = model.predict(x)
# Misal class_indices = {'FreshApple': 0, 'RottenApple': 1}
if pred[0][0] > 0.5:  # kelas 1
    print("Busuk 🤢")
else:                 # kelas 0
    print("Segar 🍏")
