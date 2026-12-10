#!/usr/bin/env python3
"""Analisis final Tugas 12: komparasi lintas model + waktu inferensi."""
from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (GradientBoostingClassifier,
                              HistGradientBoostingClassifier,
                              RandomForestClassifier)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score,
                             f1_score, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
HASIL = BASE / 'hasil'
HASIL.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROYEK / 'eksperimen_tugas_06'))
sys.path.insert(0, str(PROYEK / 'tugas_10'))
from fitur_notaris import CAT, NUM, FiturNotaris  # noqa: E402
import eksperimen_mlp as T10  # noqa: E402

SEED = 42
THR = 0.05
DATA = PROYEK / 'data' / 'berkas_notaris_terisi (2).csv'


def muat():
    raw = pd.read_csv(DATA)
    masuk = pd.to_datetime(raw['tgl_masuk'])
    selesai = pd.to_datetime(raw['tgl_selesai'])
    raw['durasi_hari'] = (selesai - masuk).dt.days
    raw['terlambat'] = (raw['durasi_hari'] > raw['sla_hari']).astype(int)
    return raw, raw.drop(columns=['terlambat']), raw['terlambat'].to_numpy()


def prep_pipeline():
    return ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')),
                          ('scale', StandardScaler())]), NUM),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore',
                                                   sparse_output=False))]),
         CAT),
    ], remainder='drop')


def metrik(y, p, t=THR):
    pred = (p >= t).astype(int)
    return {
        'accuracy': float(accuracy_score(y, pred)),
        'macro_f1': float(f1_score(y, pred, average='macro', zero_division=0)),
        'precision': float(precision_score(y, pred, zero_division=0)),
        'recall': float(recall_score(y, pred, zero_division=0)),
        'roc_auc': float(roc_auc_score(y, p)),
        'pr_auc': float(average_precision_score(y, p)),
    }


def latensi(fn, baris, ulang=300):
    for _ in range(20):
        fn(baris)
    waktu = []
    for _ in range(ulang):
        t0 = time.perf_counter()
        fn(baris)
        waktu.append((time.perf_counter() - t0) * 1000)
    return float(statistics.median(waktu))


def main():
    raw, X, y = muat()
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED)
    baris = Xte.iloc[[0]]

    model_def = [
        ('Logistic Regression (Baseline UTS)',
         LogisticRegression(max_iter=2000, random_state=SEED), 'classical'),
        ('Decision Tree default (Baseline UTS)',
         DecisionTreeClassifier(random_state=SEED), 'classical'),
        ('Decision Tree tuned (Best Classical UTS)',
         DecisionTreeClassifier(criterion='gini', max_depth=6,
                                min_samples_leaf=3, min_samples_split=16,
                                ccp_alpha=0.0035355, max_features='log2',
                                random_state=SEED), 'best'),
        ('Random Forest (Ensemble)', RandomForestClassifier(
            n_estimators=300, random_state=SEED, n_jobs=1), 'ensemble'),
        ('Gradient Boosting (Ensemble)',
         GradientBoostingClassifier(random_state=SEED), 'ensemble'),
        ('Histogram Gradient Boosting (Ensemble)',
         HistGradientBoostingClassifier(random_state=SEED), 'ensemble'),
    ]
    hasil = []
    for nama, model, kategori in model_def:
        pipe = Pipeline([('fitur', FiturNotaris().fit(Xtr)),
                         ('prep', prep_pipeline()), ('model', model)])
        pipe.fit(Xtr, ytr)
        p = pipe.predict_proba(Xte)[:, 1]
        m = metrik(yte, p)
        A = pipe.named_steps['prep'].transform(
            pipe.named_steps['fitur'].transform(Xte))
        ms_model = latensi(
            lambda a: pipe.named_steps['model'].predict_proba(a), A[[0]])
        ms_e2e = latensi(lambda b: pipe.predict_proba(b), baris)
        hasil.append({'model': nama, 'kategori': kategori, **m,
                      'latency_ms': ms_model, 'latency_e2e_ms': ms_e2e})
        print(f'{nama}: F1 {m["macro_f1"]:.4f} AUC {m["roc_auc"]:.4f} '
              f'model {ms_model:.3f} ms e2e {ms_e2e:.2f} ms')

    # MLP dari Tugas 10
    data = T10.siapkan_fitur()
    for nama, kelas, path in [
            ('MLP Baseline (Deep Learning T10)', T10.MLPBaseline,
             PROYEK / 'tugas_10' / 'hasil' / 'model_baseline.pt'),
            ('MLP Regularized (Deep Learning T10)', T10.MLPRegularized,
             PROYEK / 'tugas_10' / 'hasil' / 'model_reguler.pt')]:
        model = kelas(data['n_fitur'])
        model.load_state_dict(torch.load(path, map_location='cpu'))
        model.eval()
        # metrik dari T10
        mt = json.loads((PROYEK / 'tugas_10' / 'hasil' /
                         'metrik.json').read_text())
        kunci = 'mlp_baseline' if 'Baseline' in nama else 'mlp_reguler'
        mm = mt[kunci]
        # latensi end-to-end: transform 1 baris + forward
        fitur = FiturNotaris().fit(data['X_tr'])
        prep = prep_pipeline()
        prep.fit(fitur.transform(data['X_tr']))

        def infer(b):
            f = fitur.transform(b)
            a = prep.transform(f).astype('float32')
            with torch.no_grad():
                return torch.sigmoid(model(torch.tensor(a))).numpy()

        a_row = prep.transform(fitur.transform(data['X_test'].iloc[[0]])).astype('float32')
        ms_model = latensi(
            lambda a: torch.sigmoid(model(torch.tensor(a))).detach().numpy(), a_row)
        ms_e2e = latensi(infer, data['X_test'].iloc[[0]])
        hasil.append({
            'model': nama, 'kategori': 'deep_learning',
            'accuracy': mm['accuracy'], 'macro_f1': mm['macro_f1'],
            'precision': mm['precision'], 'recall': mm['recall'],
            'roc_auc': mm['roc_auc'], 'pr_auc': mm['pr_auc'],
            'latency_ms': ms_model, 'latency_e2e_ms': ms_e2e,
        })
        print(f'{nama}: F1 {mm["macro_f1"]:.4f} AUC {mm["roc_auc"]:.4f} '
              f'model {ms_model:.3f} ms e2e {ms_e2e:.2f} ms')

    (HASIL / 'final.json').write_text(
        json.dumps(hasil, indent=2, ensure_ascii=False), encoding='utf-8')
    print('Selesai', len(hasil))


if __name__ == '__main__':
    main()
