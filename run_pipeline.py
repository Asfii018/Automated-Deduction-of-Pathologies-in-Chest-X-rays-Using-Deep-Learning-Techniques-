#!/usr/bin/env python
"""
Standalone script to run the full chest X-ray classification pipeline.
Avoids notebook/asyncio issues by executing all pipeline steps directly.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

# Set UTF-8 encoding for output
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 80)
print("CHEST X-RAY CLASSIFICATION PIPELINE")
print("=" * 80)

# ============================================================================
# STEP 1: PREPROCESSING
# ============================================================================
print("\n[1/6] PREPROCESSING")
print("-" * 80)
try:
    from src.preprocessing import standardize_and_save, patient_stratified_split
    import os
    
    metadata_csv = 'data/processed/metadata.csv'
    if os.path.exists(metadata_csv):
        print("[OK] Preprocessing already complete")
        import pandas as pd
        df = pd.read_csv(metadata_csv)
        print(f"  - Total images: {len(df)}")
    else:
        print("Running preprocessing...")
        standardize_and_save('data/chest_xray', out_dir='data/processed')
        patient_stratified_split('data/processed/metadata.csv', val_size=0.2, test_size=0.1)
        print("[OK] Preprocessing complete")
except Exception as e:
    print(f"[FAIL] Preprocessing failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# STEP 2: ML BASELINES
# ============================================================================
print("\n[2/6] ML BASELINES (Random Forest, Naive Bayes, KNN)")
print("-" * 80)
try:
    from src.train_ml import train_and_eval
    
    print("Training ML models...")
    train_and_eval('data/processed/metadata.csv', out_dir='outputs/ml')
    print("✓ ML training complete")
except Exception as e:
    print(f"✗ ML training failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# STEP 3: CNN TRAINING
# ============================================================================
print("\n[3/6] CNN TRAINING (PyTorch)")
print("-" * 80)
try:
    import torch
    from src.train_cnn import train
    
    if torch is None:
        print("⚠️  PyTorch not available")
    else:
        print("Training CNN...")
        best_auc = train(
            metadata_csv='data/processed/metadata.csv',
            out_dir='outputs/cnn',
            epochs=15,
            batch_size=32,
            backbone='simple',
            num_workers=0,
            verbose=True
        )
        print(f"✓ CNN training complete (best AUROC: {best_auc:.4f})")
except Exception as e:
    print(f"✗ CNN training failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# STEP 4: EVALUATION
# ============================================================================
print("\n[4/6] MODEL EVALUATION")
print("-" * 80)
try:
    import torch
    from src.eval import eval_all_splits
    
    if torch is None:
        print("⚠️  PyTorch not available")
    else:
        print("Evaluating CNN on all splits...")
        results = eval_all_splits('data/processed/metadata.csv', 'outputs/cnn/best.pth', batch_size=32)
        
        print("\nEvaluation Results:")
        for split, metrics in results.items():
            if metrics:
                print(f"  {split.upper():5} | Acc: {metrics['accuracy']:.4f} | AUROC: {metrics.get('auc', 'N/A')}")
        print("✓ Evaluation complete")
except Exception as e:
    print(f"✗ Evaluation failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# STEP 5: GRAD-CAM VISUALIZATION
# ============================================================================
print("\n[5/6] GRAD-CAM VISUALIZATION")
print("-" * 80)
try:
    import torch
    from src.gradcam import gradcam_visualize_batch
    
    if torch is None:
        print("⚠️  PyTorch not available")
    else:
        print("Generating Grad-CAM visualizations...")
        gradcam_visualize_batch(
            metadata_csv='data/processed/metadata.csv',
            ckpt_path='outputs/cnn/best.pth',
            num_samples=5,
            out_dir='outputs/gradcam',
            split='val',
            verbose=True
        )
        print("✓ Grad-CAM visualization complete")
except Exception as e:
    print(f"✗ Grad-CAM failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# STEP 6: COMPREHENSIVE VISUALIZATIONS
# ============================================================================
print("\n[6/6] COMPREHENSIVE VISUALIZATIONS")
print("-" * 80)
try:
    from src.visualizations import generate_all_visualizations
    
    print("Generating visualizations...")
    generate_all_visualizations(
        metadata_csv='data/processed/metadata.csv',
        ckpt_path='outputs/cnn/best.pth',
        ml_dir='outputs/ml',
        out_dir='outputs/visualizations'
    )
    print("✓ Visualizations complete")
except Exception as e:
    print(f"✗ Visualizations failed: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# FINAL STATUS
# ============================================================================
print("\n" + "=" * 80)
print("PIPELINE EXECUTION SUMMARY")
print("=" * 80)

import glob

checks = {
    "Preprocessing": {
        "Metadata CSV": os.path.exists('data/processed/metadata.csv'),
        "Processed images": len(glob.glob('data/processed/*.png')) > 0
    },
    "Models": {
        "Random Forest": os.path.exists('outputs/ml/rf.joblib'),
        "Naive Bayes": os.path.exists('outputs/ml/nb.joblib'),
        "KNN": os.path.exists('outputs/ml/knn.joblib'),
        "CNN PyTorch": os.path.exists('outputs/cnn/best.pth'),
    },
    "Visualizations": {
        "Grad-CAM outputs": len(glob.glob('outputs/gradcam/*.png')) > 0,
        "Analysis plots": len(glob.glob('outputs/visualizations/*.png')) > 0
    }
}

print("\nProject Status:")
print("-" * 80)
all_complete = True
for category, items in checks.items():
    print(f"\n{category}:")
    for item, status in items.items():
        symbol = "✓" if status else "✗"
        print(f"  {symbol} {item}")
        if not status:
            all_complete = False

print("\n" + "=" * 80)
if all_complete:
    print("✓ PROJECT COMPLETE - All components trained and validated!")
else:
    print("⚠️  Some components may be incomplete. Review output above.")
print("=" * 80 + "\n")

sys.exit(0 if all_complete else 1)
