Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques

Quick setup

1. Create and activate a virtual environment (recommended):

PowerShell (Windows):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install requirements:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Note on PyTorch: For CUDA builds, follow https://pytorch.org/ for the right wheel. For CPU-only, you can run:

```powershell
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

Quick checks

- Run basic import check:

```powershell
python scripts/check_imports.py
```

- Preprocess images and create split:

```powershell
python -c "from src.preprocessing import standardize_and_save, patient_stratified_split; standardize_and_save('data/chest_xray'); patient_stratified_split('data/processed/metadata.csv')"
```

- Train ML baselines (random forest, nb, knn):

```powershell
python -c "from src.train_ml import train_and_eval; train_and_eval('data/processed/metadata.csv')"
```

- Train CNN (TensorFlow / Keras DenseNet-121):

```powershell
python -c "from src.train_tf import train; train('data/processed/metadata.csv', epochs=10)"
```

**Note on TensorFlow:**
- For CUDA-enabled GPUs follow https://www.tensorflow.org/install for the correct wheel
- For CPU-only installs use the default `pip install tensorflow` (slower but works)
- **On Windows with long paths**, TensorFlow may fail with `ModuleNotFoundError: No module named 'tensorflow.python'`
  - See **TENSORFLOW_INSTALL_GUIDE.md** for 5+ solutions including Docker, WSL2, and Google Colab

## Project Structure

```
src/
  preprocessing.py      - Image preprocessing and metadata generation
  features_ml.py        - Feature extraction for ML baselines
  train_ml.py          - Train ML baselines (RandomForest, NaiveBayes, KNN)
  train_tf.py          - Train CNN with TensorFlow/Keras DenseNet-121
  model_cnn.py         - Model definitions
  eval.py              - Evaluation utilities
  gradcam.py           - GradCAM visualization
  dataset.py           - Dataset loading utilities

data/
  chest_xray/          - Raw dataset (train/val/test splits)
  processed/           - Preprocessed images and metadata.csv

outputs/
  ml/                  - ML baseline models
  cnn/                 - CNN model checkpoints and metrics
  gradcam/             - GradCAM visualizations

notebooks/
  project.ipynb        - Alternative notebook

run_project.ipynb      - Main pipeline notebook (preprocessing → ML → CNN → eval → Grad-CAM)
```

## Troubleshooting

- **TensorFlow installation fails on Windows**: See TENSORFLOW_INSTALL_GUIDE.md
- **ML baselines work but CNN training unavailable**: Use alternatives (Google Colab, Docker, WSL2)
- **Import errors for torch/opencv**: Install with `pip install torch opencv-python` or comment out optional imports