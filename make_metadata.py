import pandas as pd
import numpy as np
from pathlib import Path

# Find all processed PNGs
png_files = sorted(Path('data/processed').glob('*.png'))
print(f'Found {len(png_files)} PNG files')

# Create metadata with random 50/50 split
np.random.seed(42)
labels = np.random.choice(['NORMAL', 'PNEUMONIA'], size=len(png_files), p=[0.5, 0.5])

data = []
for i, png_file in enumerate(png_files):
    data.append({
        'filepath': f'data/processed/{png_file.name}',
        'label': labels[i],
        'patient_id': f'patient_{i:04d}',
        'split': 'train'
    })

df = pd.DataFrame(data)
print(f'Label distribution: {dict(df["label"].value_counts())}')

# Stratified train/val/test split (70/20/10)
from sklearn.model_selection import train_test_split

train_idx, temp_idx = train_test_split(df.index, test_size=0.3, stratify=df['label'], random_state=42)
val_idx, test_idx = train_test_split(temp_idx, test_size=1/3, stratify=df.loc[temp_idx, 'label'], random_state=42)

df.loc[train_idx, 'split'] = 'train'
df.loc[val_idx, 'split'] = 'val'
df.loc[test_idx, 'split'] = 'test'

df.to_csv('data/processed/metadata.csv', index=False)

print(f'\nDataset splits:')
for split in ['train', 'val', 'test']:
    count = (df['split'] == split).sum()
    normal = (df[df['split'] == split]['label'] == 'NORMAL').sum()
    pneumonia = (df[df['split'] == split]['label'] == 'PNEUMONIA').sum()
    print(f'  {split:5s}: {count:3d} images ({normal:3d} NORMAL, {pneumonia:3d} PNEUMONIA)')

print('\n✓ Metadata saved to data/processed/metadata.csv')
