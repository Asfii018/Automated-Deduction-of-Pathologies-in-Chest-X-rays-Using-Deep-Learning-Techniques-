import pandas as pd
import os

df = pd.read_csv('data/processed/metadata.csv')
print(f"Original metadata rows: {len(df)}")

# Get list of actual PNG files
actual_files = set([f'data/processed/{f}' for f in os.listdir('data/processed') if f.endswith('.png')])
print(f"Actual PNG files: {len(actual_files)}")

# Convert backslashes to forward slashes for consistency
df['img'] = df['img'].str.replace('\\', '/')

# Filter to only keep entries where the file exists
df_valid = df[df['img'].isin(actual_files)].copy()
print(f"Valid metadata rows: {len(df_valid)}")

# Save cleaned metadata
df_valid.to_csv('data/processed/metadata.csv', index=False)
print(f"Saved cleaned metadata with {len(df_valid)} rows")

# Show split distribution
print("\nSplit distribution:")
print(df_valid['split'].value_counts())
