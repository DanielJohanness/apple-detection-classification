import numpy as np
import os
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tkinter import Tk, filedialog

# ===============================
# Path relatif dari skrip
# ===============================
script_dir = os.path.dirname(os.path.abspath(__file__))  # folder skrip ini
project_root = os.path.abspath(os.path.join(script_dir, '..'))  # folder project

# Path model
model_path = os.path.join(project_root, 'models', 'FreshApple_model.h5')

# Pastikan model ada
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model tidak ditemukan: {model_path}")

# ===============================
# Load model
# ===============================
model = load_model(model_path)
print("✅ Model berhasil dimuat.")

# ===============================
# Pilih gambar via file dialog
# ===============================
root = Tk()
root.withdraw()  # sembunyikan window utama
img_path = filedialog.askopenfilename(
    title="Pilih gambar untuk prediksi",
    filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")]
)

if not img_path:
    print("❌ Tidak ada gambar yang dipilih.")
    exit()

print(f"✅ Menggunakan gambar: {img_path}")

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

# ===============================
# Interpretasi output
# ===============================
# Asumsi class_indices = {'FreshApple': 0, 'RottenApple': 1}
if pred[0][0] < 0.3:
    print("Segar 🍏")
elif pred[0][0] > 0.7:
    print("Busuk 🤢")
else:
    print("❌ Gambar tidak dikenali dengan yakin")

print(f"Nilai prediksi (0=Segar,1=Busuk): {pred[0][0]:.4f}")
