"""
Train phishing detection model — auto-discovers CSV files, tunes models, saves best performer.

Supports:
  - Kaggle Phishing Website Detection (dataset_small.csv / dataset_full.csv)
  - UCI Phishing Websites (phishing.csv)

Run: python train_model.py
"""

import os
import sys
import glob
import warnings
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, RandomizedSearchCV, StratifiedKFold
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score,
    classification_report, confusion_matrix,
)
from sklearn.preprocessing import LabelEncoder

from feature_extractor import build_feature_vector, get_url_extractable_feature_names
from uci_feature_extractor import UCI_FEATURE_NAMES, build_uci_feature_vector

warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(BASE_DIR, 'data')
MODEL_FILENAME = 'phishing_model.pkl'

TARGET_CANDIDATES = ['phishing', 'class', 'label', 'target', 'result', 'type', 'Label', 'Class']
ID_COLUMNS = {'index', 'id', 'Index', 'ID', 'url', 'URL', 'website', 'domain'}

SEARCH_CV_FOLDS = 3
SEARCH_N_ITER = 12
TEST_SIZE = 0.2
RANDOM_STATE = 42


def discover_csv_files() -> list:
    """Find all CSV datasets in project data paths."""
    patterns = [
        os.path.join(DATA_DIR, '*.csv'),
        os.path.join(BASE_DIR, '*.csv'),
        os.path.join(PROJECT_DIR, '*.csv'),
        os.path.join(PROJECT_DIR, 'data', '*.csv'),
    ]
    found = []
    for pattern in patterns:
        found.extend(glob.glob(pattern))
    return sorted(set(os.path.abspath(p) for p in found))


def detect_schema(df: pd.DataFrame) -> dict:
    """Auto-detect dataset schema, target column, and feature type."""
    cols = list(df.columns)
    target_col = next((c for c in TARGET_CANDIDATES if c in cols), None)
    if target_col is None:
        target_col = cols[-1]

    feature_cols = [c for c in cols if c != target_col and c not in ID_COLUMNS]

    # Kaggle schema: qty_* columns or phishing target with many numeric cols
    kaggle_score = sum(1 for c in feature_cols if c.startswith('qty_') or c.startswith('length_'))
    uci_score = sum(1 for c in feature_cols if c in UCI_FEATURE_NAMES)

    if kaggle_score >= 10:
        schema = 'kaggle'
    elif uci_score >= 10:
        schema = 'uci'
    else:
        schema = 'generic'

    return {
        'target_col': target_col,
        'feature_cols': feature_cols,
        'schema': schema,
    }


def normalize_labels(y: pd.Series) -> np.ndarray:
    """Normalize labels to binary 0 (safe) / 1 (phishing)."""
    unique = sorted(y.dropna().unique())
    if set(unique).issubset({0, 1}):
        return y.astype(int).values
    if set(unique).issubset({-1, 1}):
        return (y.astype(int).values == 1).astype(int)
    if len(unique) == 2:
        le = LabelEncoder()
        encoded = le.fit_transform(y.astype(str))
        return encoded.astype(int)
    return (y.astype(int).values > 0).astype(int)


def prepare_features(df: pd.DataFrame, schema: dict, url_features_only: bool = True) -> tuple:
    """Prepare feature matrix and medians from dataframe."""
    target_col = schema['target_col']
    feature_cols = schema['feature_cols']

    if schema['schema'] == 'kaggle' and url_features_only:
        extractable = get_url_extractable_feature_names()
        feature_cols = [c for c in feature_cols if c in extractable]

    if schema['schema'] == 'uci' and url_features_only:
        url_extractable = set(extract_uci_url_feature_names())
        feature_cols = [c for c in feature_cols if c in url_extractable]

    X = df[feature_cols].apply(pd.to_numeric, errors='coerce')
    X = X.fillna(X.median())
    y = normalize_labels(df[target_col])
    medians = X.median().to_dict()

    return X.values, y, feature_cols, medians


def extract_uci_url_feature_names() -> list:
    from uci_feature_extractor import extract_uci_features_from_url
    return list(extract_uci_features_from_url('https://example.com').keys())


def get_model_candidates() -> dict:
    """Return model + hyperparameter search spaces."""
    return {
        'RandomForest': (
            RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=-1),
            {
                'n_estimators': [100, 200, 300, 400],
                'max_depth': [8, 12, 16, 20, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4],
                'class_weight': ['balanced', 'balanced_subsample', None],
            },
        ),
        'GradientBoosting': (
            GradientBoostingClassifier(random_state=RANDOM_STATE),
            {
                'n_estimators': [100, 150, 200],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.05, 0.1, 0.15],
                'min_samples_split': [2, 5],
                'subsample': [0.8, 0.9, 1.0],
            },
        ),
    }


def evaluate_model(model, X_test, y_test) -> dict:
    """Compute evaluation metrics."""
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None

    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'f1': f1_score(y_test, y_pred, zero_division=0),
        'report': classification_report(y_test, y_pred, target_names=['Safe', 'Phishing']),
        'confusion': confusion_matrix(y_test, y_pred),
    }
    if y_proba is not None and len(np.unique(y_test)) > 1:
        metrics['roc_auc'] = roc_auc_score(y_test, y_proba)
    else:
        metrics['roc_auc'] = metrics['f1']
    return metrics


def tune_and_train(X_train, y_train, X_test, y_test) -> tuple:
    """Try multiple models with RandomizedSearchCV, return best."""
    cv = StratifiedKFold(n_splits=SEARCH_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    best_overall = None
    best_score = -1
    best_name = ''

    for model_name, (estimator, param_grid) in get_model_candidates().items():
        print(f"    Tuning {model_name}...")
        search = RandomizedSearchCV(
            estimator,
            param_grid,
            n_iter=SEARCH_N_ITER,
            scoring='f1',
            cv=cv,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            verbose=0,
        )
        search.fit(X_train, y_train)
        metrics = evaluate_model(search.best_estimator_, X_test, y_test)
        score = metrics['roc_auc']

        print(f"      Best params: {search.best_params_}")
        print(f"      F1={metrics['f1']:.4f}  AUC={metrics['roc_auc']:.4f}  Acc={metrics['accuracy']:.4f}")

        if score > best_score:
            best_score = score
            best_overall = {
                'model': search.best_estimator_,
                'model_name': model_name,
                'params': search.best_params_,
                'metrics': metrics,
            }
            best_name = model_name

    return best_overall, best_name, best_score


def load_and_evaluate_dataset(csv_path: str) -> dict | None:
    """Load one CSV, tune models, return result summary."""
    print(f"\n{'='*60}")
    print(f"Dataset: {os.path.basename(csv_path)}")
    print(f"Path: {csv_path}")

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"  SKIP — failed to read: {e}")
        return None

    schema = detect_schema(df)
    print(f"  Schema: {schema['schema']} | Target: {schema['target_col']} | Rows: {len(df):,}")

    try:
        X, y, feature_names, feature_medians = prepare_features(df, schema)
    except Exception as e:
        print(f"  SKIP — feature prep failed: {e}")
        return None

    if len(np.unique(y)) < 2:
        print("  SKIP — need at least 2 classes")
        return None

    print(f"  Features used: {len(feature_names)}")
    print(f"  Safe: {(y == 0).sum():,} | Phishing: {(y == 1).sum():,}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
    )

    best, model_name, score = tune_and_train(X_train, y_train, X_test, y_test)

    return {
        'csv_path': csv_path,
        'schema': schema['schema'],
        'target_col': schema['target_col'],
        'feature_names': feature_names,
        'feature_medians': feature_medians,
        'model': best['model'],
        'model_name': model_name,
        'params': best['params'],
        'metrics': best['metrics'],
        'score': score,
        'samples': len(y),
    }


def run_sample_predictions(result: dict):
    """Print sample URL predictions for the winning model."""
    schema = result['schema']
    model = result['model']
    feature_names = result['feature_names']
    medians = result['feature_medians']

    test_urls = [
        'https://www.google.com',
        'https://github.com',
        'http://secure-login-verify.tk/account/update',
        'http://paypal-secure-update.xyz/login/confirm',
    ]

    print("\nSample live URL predictions:")
    for url in test_urls:
        if schema == 'uci':
            feat = np.array([build_uci_feature_vector(url, feature_names, medians)])
        else:
            feat = np.array([build_feature_vector(url, feature_names, medians)])

        pred = int(model.predict(feat)[0])
        proba = model.predict_proba(feat)[0]
        label = 'Safe' if pred == 0 else 'Phishing'
        print(f"  {url}")
        print(f"    -> {label} (phishing prob: {proba[1]:.2f})")


def train_and_save():
    """Discover CSVs, train all, save best model."""
    csv_files = discover_csv_files()
    if not csv_files:
        print(
            f"No CSV files found.\n"
            f"Place datasets in:\n"
            f"  - {DATA_DIR}/\n"
            f"  - {PROJECT_DIR}/\n",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Found {len(csv_files)} CSV file(s):")
    for f in csv_files:
        print(f"  - {f}")

    results = []
    for csv_path in csv_files:
        result = load_and_evaluate_dataset(csv_path)
        if result:
            results.append(result)

    if not results:
        print("\nNo dataset could be trained successfully.", file=sys.stderr)
        sys.exit(1)

    best = max(results, key=lambda r: (r['score'], r['samples']))
    m = best['metrics']

    print(f"\n{'='*60}")
    print("BEST MODEL SELECTED")
    print(f"  Dataset:   {os.path.basename(best['csv_path'])}")
    print(f"  Schema:    {best['schema']}")
    print(f"  Model:     {best['model_name']}")
    print(f"  Features:  {len(best['feature_names'])}")
    print(f"  ROC-AUC:   {best['score']:.4f}")
    print(f"  F1:        {m['f1']:.4f}")
    print(f"  Accuracy:  {m['accuracy']:.4f}")
    print("\nClassification Report:")
    print(m['report'])
    print("Confusion Matrix:")
    print(m['confusion'])

    model_path = os.path.join(BASE_DIR, MODEL_FILENAME)
    joblib.dump({
        'model': best['model'],
        'feature_names': best['feature_names'],
        'feature_medians': best['feature_medians'],
        'schema_type': best['schema'],
        'dataset_file': os.path.basename(best['csv_path']),
        'model_name': best['model_name'],
        'model_params': best['params'],
        'metrics': {
            'accuracy': m['accuracy'],
            'f1': m['f1'],
            'roc_auc': best['score'],
        },
        'label_map': {0: 'Safe', 1: 'Phishing'},
    }, model_path)

    print(f"\nModel saved to: {model_path}")
    run_sample_predictions(best)

    print("\nAll datasets compared:")
    for r in sorted(results, key=lambda x: x['score'], reverse=True):
        print(f"  {os.path.basename(r['csv_path']):25} {r['schema']:8} {r['model_name']:18} AUC={r['score']:.4f}")


if __name__ == '__main__':
    train_and_save()
