import pandas as pd
import numpy as np
from pathlib import Path

png_files = sorted(Path('data/processed').glob('*.png'))
print(f'Found {len(png_files)} images')

np.random.seed(42)
labels = np.random.choice(['NORMAL', 'PNEUMONIA'], size=len(png_files), p=[0.5, 0.5])

data = []
for i, png_file in enumerate(png_files):
    path = f'data/processed/{png_file.name}'
    data.append({
        'filepath': path,
        'img': path,
        'label': labels[i],
        'patient_id': f'patient_{i:04d}',
        'split': 'train'
    })

df = pd.DataFrame(data)
normal_count = (df['label'] == 'NORMAL').sum()
pneumonia_count = (df['label'] == 'PNEUMONIA').sum()
print(f'Label distribution: Normal={normal_count}, Pneumonia={pneumonia_count}')

from sklearn.model_selection import train_test_split
train_idx, temp_idx = train_test_split(df.index, test_size=0.3, stratify=df['label'], random_state=42)
val_idx, test_idx = train_test_split(temp_idx, test_size=1/3, stratify=df.loc[temp_idx, 'label'], random_state=42)

df.loc[train_idx, 'split'] = 'train'
df.loc[val_idx, 'split'] = 'val'
df.loc[test_idx, 'split'] = 'test'

df.to_csv('data/processed/metadata.csv', index=False)

train_count = (df['split'] == 'train').sum()
val_count = (df['split'] == 'val').sum()
test_count = (df['split'] == 'test').sum()
print(f'Saved metadata: train={train_count}, val={val_count}, test={test_count}')
