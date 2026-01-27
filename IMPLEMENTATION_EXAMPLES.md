# Implementation Examples

## Complete Pipeline Example

```python
# ============================================================================
# COMPLETE CHEST X-RAY CLASSIFICATION PIPELINE
# ============================================================================

import sys
sys.path.append('.')

from src.preprocessing import standardize_and_save, patient_stratified_split
from src.train_cnn import train as train_cnn
from src.eval import eval_all_splits
from src.gradcam import gradcam_visualize_batch
import os

# ============================================================================
# 1. PREPROCESSING
# ============================================================================

print(\"\\n\" + \"=\"*80)
print(\"STEP 1: PREPROCESSING\")
print(\"=\"*80)

# Standardize images and create metadata
print(\"\\nStandardizing images...\")
metadata_df = standardize_and_save(
    images_dir='data/chest_xray',
    out_dir='data/processed'
)
print(f\"✓ Processed {len(metadata_df)} images\")

# Create train/val/test splits with patient stratification
print(\"\\nCreating train/val/test splits...\")
patient_stratified_split(
    metadata_csv='data/processed/metadata.csv',
    val_size=0.2,
    test_size=0.1,
    seed=42
)
print(\"✓ Splits created\")

# ============================================================================
# 2. MODEL TRAINING
# ============================================================================

print(\"\\n\" + \"=\"*80)
print(\"STEP 2: MODEL TRAINING\")
print(\"=\"*80)

best_auc = train_cnn(
    metadata_csv='data/processed/metadata.csv',
    out_dir='outputs/cnn',
    epochs=30,
    batch_size=32,
    backbone='simple',
    num_workers=4,
    verbose=True
)

print(f\"\\n✓ Training complete! Best AUROC: {best_auc:.4f}\")

# ============================================================================
# 3. MODEL EVALUATION
# ============================================================================

print(\"\\n\" + \"=\"*80)
print(\"STEP 3: MODEL EVALUATION\")
print(\"=\"*80)

results = eval_all_splits(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    batch_size=32
)

# ============================================================================
# 4. VISUALIZATION
# ============================================================================

print(\"\\n\" + \"=\"*80)
print(\"STEP 4: VISUALIZATION\")
print(\"=\"*80)

gradcam_visualize_batch(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    num_samples=10,
    out_dir='outputs/gradcam',
    split='val',
    verbose=True
)

print(\"\\n✓ All steps complete!\")
```

---

## Individual Component Examples

### Example 1: Custom Data Loading

```python
from src.dataset import get_dataloaders

# Get all dataloaders at once
loaders = get_dataloaders(
    metadata_csv='data/processed/metadata.csv',
    batch_size=64,
    num_workers=8
)

train_loader = loaders['train']
val_loader = loaders['val']
test_loader = loaders['test']
labels = loaders['labels']

print(f\"Classes: {labels}\")
print(f\"Train batches: {len(train_loader)}\")
print(f\"Val batches: {len(val_loader)}\")
print(f\"Test batches: {len(test_loader)}\")

# Iterate through training data
for batch_idx, (images, labels_batch) in enumerate(train_loader):
    print(f\"Batch {batch_idx}: images shape {images.shape}, labels shape {labels_batch.shape}\")
    if batch_idx == 2:
        break
```

### Example 2: Training with Custom Parameters

```python
from src.train_cnn import train

# Train with DenseNet backbone
auc = train(
    metadata_csv='data/processed/metadata.csv',
    out_dir='outputs/cnn_densenet',
    epochs=50,
    batch_size=16,  # Smaller batch for more frequent updates
    backbone='densenet',
    num_workers=4,
    verbose=True
)

print(f\"Best AUROC: {auc:.4f}\")
```

### Example 3: Evaluation on Different Splits

```python
from src.eval import eval_model

# Evaluate on each split individually
print(\"TRAINING SET EVALUATION:\")
train_results = eval_model(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    split='train',
    batch_size=32,
    verbose=True
)

print(\"\\nVALIDATION SET EVALUATION:\")
val_results = eval_model(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    split='val',
    batch_size=32,
    verbose=True
)

print(\"\\nTEST SET EVALUATION:\")
test_results = eval_model(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    split='test',
    batch_size=32,
    verbose=True
)

# Compare results
print(\"\\n\" + \"=\"*60)
print(\"PERFORMANCE SUMMARY\")
print(\"=\"*60)
for split, results in [('Train', train_results), ('Val', val_results), ('Test', test_results)]:
    print(f\"{split:5} | Acc: {results['accuracy']:.4f} | AUROC: {results.get('auc', 'N/A')}\")
```

### Example 4: Selective Grad-CAM Visualization

```python
from src.gradcam import gradcam_visualize

# Visualize single sample
gradcam_visualize(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    sample_idx=0,  # First sample
    out_dir='outputs/gradcam_single',
    num_samples=1,
    split='test',
    verbose=True
)

# Visualize multiple samples from test set
gradcam_visualize(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    sample_idx=50,  # Start from sample 50
    out_dir='outputs/gradcam_batch',
    num_samples=15,  # Generate 15 visualizations
    split='test',
    verbose=True
)
```

### Example 5: Direct Model Inference

```python
import torch
from torchvision import transforms
from PIL import Image
from src.model_cnn import SimpleCNN

# Load model
ckpt = torch.load('outputs/cnn/best.pth', map_location='cpu')
model = SimpleCNN(num_classes=len(ckpt['labels']))
model.load_state_dict(ckpt['model_state'])
model.eval()

# Prepare image
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.5], std=[0.25])
])

img = Image.open('data/processed/000000.png').convert('L')
img_tensor = transform(img).unsqueeze(0)

# Get prediction
with torch.no_grad():
    output = model(img_tensor)
    probs = torch.softmax(output, dim=1)
    pred_idx = torch.argmax(probs, dim=1).item()
    confidence = probs[0, pred_idx].item()

label_names = ckpt['labels']
print(f\"Prediction: {label_names[pred_idx]}\")
print(f\"Confidence: {confidence:.2%}\")
print(f\"\\nProbabilities:\")
for i, label in enumerate(label_names):
    print(f\"  {label}: {probs[0, i].item():.2%}\")
```

### Example 6: Batch Prediction

```python
import torch
import numpy as np
from src.dataset import get_dataloaders
from src.model_cnn import SimpleCNN

# Load model
ckpt = torch.load('outputs/cnn/best.pth', map_location='cpu')
model = SimpleCNN(num_classes=len(ckpt['labels']))
model.load_state_dict(ckpt['model_state'])
model.eval()

# Get test loader
loaders = get_dataloaders('data/processed/metadata.csv', batch_size=32)
test_loader = loaders['test']

# Batch prediction
all_probs = []
all_preds = []

with torch.no_grad():
    for images, _ in test_loader:
        outputs = model(images)
        probs = torch.softmax(outputs, dim=1).numpy()
        preds = np.argmax(probs, axis=1)
        
        all_probs.extend(probs)
        all_preds.extend(preds)

print(f\"Total predictions: {len(all_preds)}\")
print(f\"Unique predictions: {np.unique(all_preds)}\")
```

### Example 7: Training with Custom Loss Weighting

```python
from src.train_cnn import train
import pandas as pd
import numpy as np

# Analyze class distribution
df = pd.read_csv('data/processed/metadata.csv')
train_df = df[df['split'] == 'train']
class_counts = train_df['label'].value_counts()

print(\"Class distribution:\")
for label, count in class_counts.items():
    percentage = count / len(train_df) * 100
    print(f\"  {label}: {count} ({percentage:.1f}%)\")

# Train with automatic class balancing (focal loss)
train(
    metadata_csv='data/processed/metadata.csv',
    out_dir='outputs/cnn_balanced',
    epochs=20,
    batch_size=32,
    backbone='simple'
)
```

### Example 8: Model Checkpointing and Resume

```python
import torch
from src.train_cnn import train

# Save checkpoint
checkpoint_path = 'outputs/cnn/my_checkpoint.pth'

# Train and save
best_auc = train(
    metadata_csv='data/processed/metadata.csv',
    out_dir='outputs/cnn',
    epochs=30,
    batch_size=32
)

# Load checkpoint later
ckpt = torch.load(checkpoint_path, map_location='cpu')
print(f\"Loaded checkpoint from epoch: {ckpt.get('epoch', 'N/A')}\")
print(f\"Best AUROC: {ckpt.get('best_auc', 'N/A')}\")
print(f\"Model classes: {ckpt['labels']}\")
```

### Example 9: Performance Analysis

```python
from src.eval import eval_all_splits
import pandas as pd

# Evaluate all splits
results = eval_all_splits('data/processed/metadata.csv', 'outputs/cnn/best.pth')

# Create comparison table
performance_data = []
for split, metrics in results.items():
    performance_data.append({
        'Split': split.upper(),
        'Accuracy': f\"{metrics['accuracy']:.4f}\",
        'AUROC': f\"{metrics.get('auc', 'N/A')}\",
        'Samples': len(metrics['targets'])
    })

df_performance = pd.DataFrame(performance_data)
print(df_performance.to_string(index=False))

# Calculate overfitting metrics
if 'train' in results and 'val' in results:
    train_acc = results['train']['accuracy']
    val_acc = results['val']['accuracy']
    gap = train_acc - val_acc
    print(f\"\\nOverfitting gap: {gap:.4f}\")
    if gap > 0.1:
        print(\"⚠️  Potential overfitting detected!\")
```

### Example 10: Grad-CAM Analysis

```python
from src.gradcam import gradcam_visualize
import glob
from PIL import Image

# Generate visualizations
gradcam_visualize(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    sample_idx=0,
    num_samples=20,
    out_dir='outputs/gradcam_analysis',
    split='test',
    verbose=True
)

# Analyze generated visualizations
viz_files = sorted(glob.glob('outputs/gradcam_analysis/*.png'))
print(f\"\\nGenerated {len(viz_files)} visualizations\")
print(\"\\nFirst few visualizations:\")
for i, file in enumerate(viz_files[:5]):
    img = Image.open(file)
    print(f\"  {i+1}. {file} ({img.size})\")
```

---

## Advanced Customization

### Custom Data Augmentation

```python
from torchvision import transforms

custom_transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.RandomRotation(10),
    transforms.RandomAffine(degrees=0, translate=(0.1, 0.1)),
    transforms.GaussianBlur(kernel_size=3),
    transforms.Normalize(mean=[0.5], std=[0.25])
])

# Use with dataset
from src.dataset import XRayDataset
ds = XRayDataset('data/processed/metadata.csv', split='train', transform=custom_transform)
```

### Custom Loss Function

```python
from src.train_cnn import train

# The training script already uses ClassBalancedFocalLoss
# Modify src/train_cnn.py to use different loss if needed

from torch import nn

# Example: Cross-entropy with class weights
import numpy as np
df = pd.read_csv('data/processed/metadata.csv')
train_df = df[df['split'] == 'train']
class_counts = train_df['label'].value_counts().sort_index().values
weights = 1.0 / class_counts
weights = weights / weights.sum()

criterion = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32))
```

---

## Performance Optimization Tips

1. **Batch Size Tuning**
   ```python
   # For more GPU memory: increase batch_size
   train(..., batch_size=64)
   
   # For limited memory: decrease batch_size
   train(..., batch_size=16)
   ```

2. **Workers Configuration**
   ```python
   # For CPU bottleneck: increase workers
   get_dataloaders(..., num_workers=8)
   
   # For memory issues: reduce workers
   get_dataloaders(..., num_workers=0)
   ```

3. **Learning Rate Schedule**
   - Current: CosineAnnealingLR (smooth decay)
   - Alternative: ReduceLROnPlateau (adaptive)

4. **Gradient Accumulation**
   - Modify train_cnn.py to accumulate gradients over multiple batches

---

For more examples and advanced usage, see the complete source code in `src/` directory.
