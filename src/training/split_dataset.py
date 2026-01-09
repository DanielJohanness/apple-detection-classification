import os
import random
import shutil

# Folder dataset awal
source_dir = '../dataset'  # sesuaikan dengan letak folder dataset

# Folder tujuan
dest_dirs = ['train', 'val', 'test']
classes = ['FreshApple', 'RottenApple']

# Persentase pembagian
split_ratio = {'train': 0.7, 'val': 0.2, 'test': 0.1}

# Buat folder tujuan
for d in dest_dirs:
    for c in classes:
        os.makedirs(os.path.join('../dataset_split', d, c), exist_ok=True)

# Proses pembagian
for c in classes:
    images = os.listdir(os.path.join(source_dir, c))
    random.shuffle(images)
    total = len(images)
    
    train_end = int(split_ratio['train'] * total)
    val_end = train_end + int(split_ratio['val'] * total)
    
    for i, img in enumerate(images):
        src_path = os.path.join(source_dir, c, img)
        
        if i < train_end:
            dst_path = os.path.join('../dataset_split/train', c, img)
        elif i < val_end:
            dst_path = os.path.join('../dataset_split/val', c, img)
        else:
            dst_path = os.path.join('../dataset_split/test', c, img)
        
        shutil.copy(src_path, dst_path)

print("🎉 Pembagian dataset selesai! Cek folder 'dataset_split'.")
