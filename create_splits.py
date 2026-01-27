import pandas as pd
from src.preprocessing import patient_stratified_split

# Apply the corrected patient_stratified_split to create train/val/test
print("Creating proper train/val/test splits...")
df = patient_stratified_split('data/processed/metadata.csv', val_size=0.2, test_size=0.1, seed=42)

print("\nFinal split distribution:")
print(df['split'].value_counts().sort_index())
print("\nMetadata saved!")
