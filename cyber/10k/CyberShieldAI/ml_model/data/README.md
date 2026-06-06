# Kaggle Phishing Website Detection Dataset

Download the dataset and place `dataset_small.csv` (or `dataset_full.csv`) in this folder.

**Kaggle:** https://www.kaggle.com/datasets/arnavs19/phishing-websites-dataset

## Option 1 — Kaggle CLI

```bash
pip install kaggle
# Configure ~/.kaggle/kaggle.json with your API token
kaggle datasets download -d arnavs19/phishing-websites-dataset -p . --unzip
```

## Option 2 — Manual download

1. Open the Kaggle dataset page
2. Download `dataset_small.csv` (58,645 samples, balanced)
3. Save it to this `data/` folder

## Train the model

```bash
cd ..
python train_model.py
```

The script loads features directly from the CSV (111 features + `phishing` label).
No static/synthetic URL lists are used.
