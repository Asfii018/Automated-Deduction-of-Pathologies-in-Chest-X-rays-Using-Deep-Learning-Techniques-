# COMMAND REFERENCE - Copy & Paste Commands

## 🎯 QUICK COMMANDS TO RUN YOUR PROJECT

### 1️⃣ RUN ML BASELINES (Works Now - 3 min)

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

python -c "
from src.train_ml import train_and_eval
train_and_eval('data/processed/metadata.csv', out_dir='outputs/ml')
print('✓ All 3 ML models trained and saved')
"
```

### 2️⃣ VERIFY DATA IS READY

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

python -c "
import pandas as pd
df = pd.read_csv('data/processed/metadata.csv')
print(f'Total images: {len(df)}')
print(f'Splits: {df.groupby(\"split\").size()}')
print(f'Labels: {df.groupby(\"label\").size()}')
"
```

### 3️⃣ RUN FULL NOTEBOOK

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Open in VS Code with notebook extension
code run_project.ipynb
# Then: Click the ▶️ play buttons to run cells
```

### 4️⃣ TRAIN CNN (AFTER FIXING TensorFlow)

**Option A: Google Colab (Recommended)**
```
1. Upload project to Google Drive
2. Open https://colab.research.google.com
3. Paste first cell:
   
   from google.colab import drive
   drive.mount('/content/drive')
   %cd /content/drive/MyDrive/CXR_Project

4. Run notebook cells 1-5
5. Download best.h5
```

**Option B: Docker**
```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

docker run --rm -v ${PWD}:/workspace -w /workspace tensorflow/tensorflow:latest `
  python -c "from src.train_tf import train; train('data/processed/metadata.csv', epochs=5)"

# Model saves to: outputs/cnn/best.h5
```

**Option C: Short-path Fix**
```powershell
# Copy to C:\ drive (shorter path)
mkdir C:\cxr_project
xcopy "d:\own project\Automated Deduction...\*" "C:\cxr_project\" /E /I

cd C:\cxr_project

# Create venv
python -m venv venv_short
venv_short\Scripts\activate

# Install TensorFlow
pip install tensorflow==2.20.0

# Train
python -c "from src.train_tf import train; train('data/processed/metadata.csv', epochs=5)"
```

### 5️⃣ CHECK ML MODELS WERE TRAINED

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# List model files
ls outputs/ml/

# Output should show:
#   knn.joblib (large file)
#   nb.joblib  (small file)
#   rf.joblib  (medium file)
```

### 6️⃣ CHECK IF PREPROCESSING IS DONE

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Check metadata file
ls data/processed/metadata.csv

# Verify data
python -c "
import os
print('Processed images:')
for split in ['train', 'val', 'test']:
    path = f'data/processed/{split}'
    for label in ['NORMAL', 'PNEUMONIA']:
        count = len([f for f in os.listdir(f'{path}/{label}') if f.endswith('.png')])
        print(f'  {split}/{label}: {count} images')
"
```

### 7️⃣ INSTALL MISSING DEPENDENCIES (If Needed)

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Activate venv (if not already active)
.venv_short\Scripts\activate

# Install all requirements
pip install -r requirements.txt

# Or install specific packages
pip install pandas scikit-learn numpy pillow matplotlib joblib tqdm
```

### 8️⃣ RUN EVALUATION (After CNN Training)

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

python -c "
import os
from tensorflow import keras
import pandas as pd
import numpy as np
from sklearn.metrics import classification_report

# Load model
model = keras.models.load_model('outputs/cnn/best.h5')

# Load validation data
df = pd.read_csv('data/processed/metadata.csv')
val_df = df[df['split']=='val']

# Prepare images
from src.train_tf import _parse_image
imgs = val_df['img'].tolist()
labels = val_df['label'].tolist()

ds = [_parse_image(p).numpy() for p in imgs]
X = np.stack(ds)

# Get predictions
preds = model.predict(X)
y_pred = np.argmax(preds, axis=1)

# Print results
unique_labels = sorted(df[df['split']=='train']['label'].unique())
print('CNN Evaluation Results:')
print(classification_report(labels, y_pred, target_names=unique_labels))
"
```

### 9️⃣ GENERATE GRAD-CAM VISUALIZATIONS (Optional)

```powershell
# First, install PyTorch
pip install torch torchvision

# Then run in notebook cell 7
# Or run directly:

cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

python -c "
from src.gradcam import gradcam_visualize
import pandas as pd

metadata_csv = 'data/processed/metadata.csv'
ckpt_path = 'outputs/cnn/best.pth'  # or .h5 if using TensorFlow

# Generate 5 visualizations
for i in range(5):
    try:
        gradcam_visualize(metadata_csv, ckpt_path, sample_idx=i, out_dir='outputs/gradcam')
    except Exception as e:
        print(f'Could not generate Grad-CAM for sample {i}: {e}')

print('Grad-CAM visualizations saved to outputs/gradcam/')
"
```

### 🔟 CHECK PROJECT STATUS

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Show structure
Write-Host "Project Structure:"
ls -Recurse -Include "*.py", "*.ipynb", "*.csv" | ForEach-Object {
    Write-Host "  $($_.FullName -replace [regex]::Escape($PWD), '.')"
}

# Count files
Write-Host ""
Write-Host "File Counts:"
Write-Host "  Python files: $(ls src/*.py | Measure-Object | % Count)"
Write-Host "  Notebooks: $(ls *.ipynb | Measure-Object | % Count)"
Write-Host "  Docs: $(ls *.md | Measure-Object | % Count)"
Write-Host "  Models: $(ls outputs/ml/*.joblib | Measure-Object | % Count)"
```

---

## 🔧 TROUBLESHOOTING COMMANDS

### If you get "ModuleNotFoundError: tensorflow"

```powershell
# Check TensorFlow installation
python -c "import tensorflow as tf; print(f'TensorFlow {tf.__version__} installed')"

# If fails, try: See TENSORFLOW_INSTALL_GUIDE.md
# Solutions: Colab, Docker, WSL2, short-path, conda
```

### If you get "No module named 'src'"

```powershell
# Make sure you're in the right directory
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Check you're in the right place
pwd
# Should end with "...Using Deep Learning Techniques"

# Then try again
python -c "from src.preprocessing import *; print('OK')"
```

### If you get "File not found" for data

```powershell
# Check preprocessing was done
ls data/processed/metadata.csv

# If missing, run preprocessing:
python -c "
from src.preprocessing import standardize_and_save
standardize_and_save('data/chest_xray', out_dir='data/processed')
"
```

### If notebook cells fail

```powershell
# Open notebook in VS Code
code run_project.ipynb

# Run cells in order (top to bottom):
# Cell 1: Setup imports
# Cell 2: Environment check
# Cell 3: Preprocessing
# Cell 4: ML training
# Cell 5: CNN training
# Cell 6: Evaluation
# Cell 7: Grad-CAM
```

### If CUDA errors appear (GPU issues)

```powershell
# That's OK! CPU will work fine (just slower)
# For GPU, use Google Colab (faster, free GPU)

# Or disable GPU locally:
set CUDA_VISIBLE_DEVICES=-1
python src/train_tf.py
```

---

## 📊 VALIDATION COMMANDS

### Verify all files are in place

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

# Check data
Write-Host "Checking data:"
Write-Host "  Metadata: $(Test-Path data/processed/metadata.csv)"
Write-Host "  Train images: $((ls data/processed/train -Recurse | ? {$_.Extension -eq '.png'} | Measure-Object).Count)"

# Check code
Write-Host ""
Write-Host "Checking code:"
ls src/*.py | ForEach-Object { Write-Host "  ✓ $($_.Name)" }

# Check models
Write-Host ""
Write-Host "Checking ML models:"
ls outputs/ml/*.joblib | ForEach-Object { Write-Host "  ✓ $($_.Name)" }

# Check docs
Write-Host ""
Write-Host "Checking documentation:"
ls *.md | ForEach-Object { Write-Host "  ✓ $($_.Name)" }
```

### Test imports

```powershell
cd "d:\own project\Automated Deduction of Pathologies in Chest X-rays Using Deep Learning Techniques"

python -c "
import sys
print('Testing imports...')

try:
    from src import preprocessing; print('✓ preprocessing')
except Exception as e: print(f'✗ preprocessing: {e}')

try:
    from src import train_ml; print('✓ train_ml')
except Exception as e: print(f'✗ train_ml: {e}')

try:
    from src import train_tf; print('✓ train_tf (code OK)')
except Exception as e: print(f'⚠ train_tf: {e}')

try:
    from src import gradcam; print('✓ gradcam (code OK)')
except Exception as e: print(f'⚠ gradcam: {e}')

try:
    import torch; print('✓ PyTorch')
except: print('⚠ PyTorch not installed (optional)')

try:
    import tensorflow; print('✓ TensorFlow')
except: print('⚠ TensorFlow not working (choose solution from guide)')
"
```

---

## 📝 ONE-LINER COMMANDS

```powershell
# Everything at once (if TensorFlow fixed)
cd "d:\own project\..." && python src/train_ml.py && python src/train_tf.py

# Check all statuses
ls data/processed/metadata.csv; ls outputs/ml/; ls run_project.ipynb

# Run single ML model
python -c "from sklearn.ensemble import RandomForestClassifier; from src.train_ml import get_train_data; X, y = get_train_data('data/processed/metadata.csv'); rf = RandomForestClassifier(n_estimators=100); rf.fit(X, y); print(f'RF trained with {len(X)} samples')"

# Count images
python -c "import os; print(sum(len(f) for _, _, f in os.walk('data/processed')))"

# Show model sizes
ls -lh outputs/ml/ | ForEach-Object { Write-Host "$($_.Name): $($_.Length/1MB)MB" }
```

---

## 🚀 RECOMMENDED EXECUTION SEQUENCE

### IMMEDIATE (Now - 3 min):
```
1. Run ML baselines (Command 1)
2. Verify models created (Command 5)
```

### SHORT TERM (Within 1 hour):
```
1. Choose TensorFlow solution
2. Run CNN training (Command 4)
3. Run evaluation (Command 8)
```

### OPTIONAL (Adds interpretability):
```
1. Install PyTorch (Command 7)
2. Generate Grad-CAM (Command 9)
```

---

**Copy & paste these commands to get your project running!**

Questions? See `RUN_NOW.md` for more details.
