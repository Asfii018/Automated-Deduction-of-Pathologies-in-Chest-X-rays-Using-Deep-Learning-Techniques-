"""Recreate metadata CSV from existing processed PNG files."""

import pandas as pd
from pathlib import Path
import os

processed_dir = Path('data/processed')
metadata_csv = processed_dir / 'metadata.csv'

# Find all PNG files
png_files = sorted(processed_dir.glob('*.png'))
print(f"Found {len(png_files)} PNG files")

if len(png_files) == 0:
    print("ERROR: No PNG files found in data/processed/")
    exit(1)

# Extract labels from filenames (e.g., "NORMAL_001.png" or "PNEUMONIA_001.png")
data = []
for png_file in png_files:
    name = png_file.stem  # filename without extension
    
    # Extract label (first part before underscore)
    if '_' in name:
        label = name.split('_')[0]
    else:
        # Fallback if no underscore
        label = 'UNKNOWN'
    
    # Only accept NORMAL or PNEUMONIA
    if label not in ['NORMAL', 'PNEUMONIA']:
        print(f"WARNING: Skipping {name} (label={label})")
        continue
    
    data.append({
        'filepath': str(png_file.relative_to(processed_dir.parent)),
        'label': label,
        'patient_id': name,  # Use filename as patient_id for now
        'split': 'train'  # Default to train; will be reassigned
    })

print(f"Creating DataFrame with {len(data)} images...")
df = pd.DataFrame(data)

print("\nLabel distribution:")
print(df['label'].value_counts())

# Assign train/val/test splits using stratification
from sklearn.model_selection import train_test_split

# First split: train (70%) vs temp (30%)
train_idx, temp_idx = train_test_split(
    df.index, test_size=0.3, stratify=df['label'], random_state=42
)

# Second split: val (20% of total) and test (10% of total) from temp
val_idx, test_idx = train_test_split(
    temp_idx, test_size=1/3, stratify=df.loc[temp_idx, 'label'], random_state=42
)

df.loc[train_idx, 'split'] = 'train'
df.loc[val_idx, 'split'] = 'val'
df.loc[test_idx, 'split'] = 'test'

print("\nSplit distribution:")
print(df['split'].value_counts())
print(f"  Train: {(df['split'] == 'train').sum()}")
print(f"  Val: {(df['split'] == 'val').sum()}")
print(f"  Test: {(df['split'] == 'test').sum()}")

# Save metadata
df.to_csv(metadata_csv, index=False)
print(f"\n✓ Metadata saved to {metadata_csv}")
