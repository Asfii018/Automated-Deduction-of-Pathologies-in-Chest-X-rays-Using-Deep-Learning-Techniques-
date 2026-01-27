# Quick Reference Guide

## 🚀 Quick Start

### Run Complete Pipeline
1. Open `run_project.ipynb` in VS Code
2. Execute cells from top to bottom
3. Results saved to `outputs/`

### Run Individual Components

#### Preprocess Data
```bash
python -c "from src.preprocessing import standardize_and_save, patient_stratified_split; standardize_and_save('data/chest_xray'); patient_stratified_split('data/processed/metadata.csv', val_size=0.2, test_size=0.1)"
```

#### Train Model
```bash
python -c "from src.train_cnn import train; train('data/processed/metadata.csv', epochs=30)"
```

#### Evaluate Model
```bash
python -c "from src.eval import eval_all_splits; eval_all_splits('data/processed/metadata.csv', 'outputs/cnn/best.pth')"
```

#### Generate Visualizations
```bash
python -c "from src.gradcam import gradcam_visualize_batch; gradcam_visualize_batch('data/processed/metadata.csv', 'outputs/cnn/best.pth', num_samples=5)"
```

---

## 📊 Data Pipeline

```
Raw Images (data/chest_xray/)
    ↓
Standardization (128x128, grayscale)
    ↓
Train/Val/Test Split (0.7/0.2/0.1)
    ↓
Metadata CSV (data/processed/metadata.csv)
    ↓
DataLoaders with Weighted Sampling
    ↓
Model Training
```

---

## 🧠 Model Architecture

**SimpleCNN:**
- Conv2d(1→32) + ReLU + MaxPool
- Conv2d(32→64) + ReLU + MaxPool
- Conv2d(64→128) + ReLU + AdaptiveAvgPool
- Linear(128→256) + Dropout + Linear(256→Classes)

**Alternative: DenseNet-121**
- Pretrained backbone with custom head
- Adapted for grayscale input (Conv2d(1→64))
- Dropout and Dense classification layer

---

## 📈 Key Metrics

| Metric | Computation |
|--------|------------|
| **Accuracy** | Correct predictions / Total predictions |
| **AUROC** | Area under ROC curve (macro-averaged) |
| **Precision** | True Positives / (TP + FP) per class |
| **Recall** | True Positives / (TP + FN) per class |
| **F1-Score** | Harmonic mean of precision & recall |

---

## 🎨 Grad-CAM Visualization

Shows which regions of X-ray influenced model decision:
- **Left Panel:** Original grayscale image
- **Middle Panel:** CAM heatmap (red=high activation)
- **Right Panel:** Overlay (heatmap + original)

Prediction indicator:
- ✓ Correct prediction
- ✗ Incorrect prediction

---

## 📁 Output Structure

```
outputs/
├── cnn/
│   ├── best.pth          ← Best model checkpoint
│   └── metrics.txt       ← Training metrics
├── ml/
│   ├── rf.joblib         ← Random Forest
│   ├── nb.joblib         ← Naive Bayes
│   └── knn.joblib        ← KNN
└── gradcam/
    └── gradcam_sample_*.png  ← Visualizations
```

---

## 🔧 Parameters

### Training
```python
train(
    metadata_csv='data/processed/metadata.csv',
    out_dir='outputs/cnn',
    epochs=30,              # Number of training epochs
    batch_size=32,          # Samples per batch
    backbone='simple',      # 'simple' or 'densenet'
    num_workers=4,          # DataLoader workers
    verbose=True            # Print progress
)
```

### Evaluation
```python
eval_model(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    split='val',            # 'train', 'val', or 'test'
    batch_size=32,
    verbose=True
)
```

### Visualization
```python
gradcam_visualize_batch(
    metadata_csv='data/processed/metadata.csv',
    ckpt_path='outputs/cnn/best.pth',
    num_samples=10,         # Number to visualize
    split='val',            # 'val' or 'test'
    out_dir='outputs/gradcam',
    verbose=True
)
```

---

## ⚙️ Hyperparameters

**Model:**
- Input size: 128×128 pixels
- Backbone: SimpleCNN or DenseNet-121
- Classes: 2 (NORMAL, PNEUMONIA)

**Training:**
- Optimizer: Adam (lr=1e-4, weight_decay=1e-5)
- Loss: Class-Balanced Focal Loss
- Scheduler: CosineAnnealingLR
- Batch size: 32
- Default epochs: 30

**Data:**
- Train: 70%
- Validation: 20%
- Test: 10%
- Stratification: By patient ID

---

## 🐛 Common Issues

| Issue | Solution |
|-------|----------|
| PyTorch not found | `pip install torch torchvision` |
| No checkpoint found | Train model first |
| CUDA out of memory | Reduce `batch_size` |
| No metadata.csv | Run preprocessing first |
| Empty test split | Check data availability |

---

## 📚 API Reference

### Dataset Module
- `XRayDataset(metadata_csv, split, transform)` - Dataset class
- `get_dataloaders(metadata_csv, batch_size, num_workers)` - Create loaders
- `make_weighted_sampler(metadata_csv)` - Balanced sampling

### Training Module
- `train(metadata_csv, out_dir, epochs, ...)` - Train model

### Evaluation Module
- `eval_model(metadata_csv, ckpt_path, split, ...)` - Evaluate single split
- `eval_all_splits(metadata_csv, ckpt_path, ...)` - Evaluate all splits

### Visualization Module
- `GradCAM(model, target_layer)` - CAM generator class
- `gradcam_visualize(...)` - Generate visualizations
- `gradcam_visualize_batch(...)` - Batch visualization

---

## 📝 Notebook Cells Order

1. **Setup and Imports** - Environment configuration
2. **Preprocessing** - Image standardization and splitting
3. **ML Baselines** - Traditional ML models
4. **CNN Training** - Deep learning model training
5. **Evaluation** - Performance assessment
6. **Grad-CAM** - Visualization generation
7. **Summary** - Project status
8. **Usage Guide** - How to use components

---

## 🎯 Expected Results

**Typical Performance:**
- CNN Accuracy: 75-90% (depends on data)
- AUROC: 0.80-0.95 (macro-averaged)
- Training time: 5-30 minutes (CPU/GPU)

**Output Files:**
- Model checkpoint: ~5-50 MB
- Grad-CAM images: 100-500 KB each
- Metadata CSV: <1 MB

---

For detailed information, see `PROJECT_UPDATE.md`
