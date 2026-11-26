#!/usr/bin/env python3
"""Eksperimen Tugas 10 Kelompok 02 — MLP vs baseline Classical ML UTS.

Protokol:
- Dataset dan split test identik dengan Proposal UTS (34 berkas, seed 42).
- Data latih 135 dipecah menjadi 108 train + 27 validation (stratified, seed 42).
- Imputer, OneHotEncoder, dan StandardScaler hanya di-fit pada 108 data latih.
- Dua varian MLP: Baseline (tanpa BatchNorm/Dropout) dan Regularized
  (BatchNorm + Dropout + AdamW + Early Stopping).
- Ambang keputusan dipilih dari validation set (F2), lalu dikunci untuk test.
- Pembanding: Decision Tree tuned dari Tugas 06/UTS.
"""
from __future__ import annotations

import copy
import json
import random
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, average_precision_score,
                             confusion_matrix, f1_score, log_loss,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from torch.utils.data import DataLoader, TensorDataset

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
HASIL = BASE / 'hasil'
GAMBAR = BASE / 'gambar'
for p in (HASIL, GAMBAR):
    p.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROYEK / 'eksperimen_tugas_06'))
from fitur_notaris import CAT, NUM, FiturNotaris  # noqa: E402

SEED = 42
torch.set_num_threads(1)
SEEDS = [42, 2024, 7, 123, 321]
DATA = PROYEK / 'data' / 'berkas_notaris_terisi (2).csv'
BIRU = '#245a81'
MERAH = '#bd493f'
HIJAU = '#2f7d5c'
ABU = '#697684'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9,
    'axes.titlesize': 10, 'axes.titleweight': 'bold',
    'axes.labelsize': 9, 'figure.dpi': 200,
})


def set_seed(s):
    random.seed(s)
    np.random.seed(s)
    torch.manual_seed(s)
    torch.cuda.manual_seed_all(s)
    torch.use_deterministic_algorithms(True, warn_only=True)


def muat_data():
    raw = pd.read_csv(DATA)
    masuk = pd.to_datetime(raw['tgl_masuk'])
    selesai = pd.to_datetime(raw['tgl_selesai'])
    raw['durasi_hari'] = (selesai - masuk).dt.days
    raw['terlambat'] = (raw['durasi_hari'] > raw['sla_hari']).astype(int)
    y = raw['terlambat'].to_numpy()
    X = raw.drop(columns=['terlambat'])
    return raw, X, y


def siapkan_fitur():
    raw, X, y = muat_data()
    X_train_full, X_test, y_train_full, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED)
    X_tr, X_va, y_tr, y_va = train_test_split(
        X_train_full, y_train_full, test_size=0.20, stratify=y_train_full,
        random_state=SEED)

    fitur = FiturNotaris().fit(X_tr)
    f_tr, f_va, f_te = (fitur.transform(d) for d in (X_tr, X_va, X_test))
    prep = ColumnTransformer([
        ('num', Pipeline([
            ('impute', SimpleImputer(strategy='median')),
            ('scale', StandardScaler()),
        ]), NUM),
        ('cat', Pipeline([
            ('impute', SimpleImputer(strategy='most_frequent')),
            ('onehot', OneHotEncoder(handle_unknown='ignore',
                                     sparse_output=False)),
        ]), CAT),
    ], remainder='drop')
    a_tr = prep.fit_transform(f_tr)
    a_va = prep.transform(f_va)
    a_te = prep.transform(f_te)
    return {
        'raw': raw, 'y': y,
        'X_tr': X_tr, 'X_va': X_va, 'X_test': X_test,
        'y_tr': y_tr, 'y_va': y_va, 'y_test': y_test,
        'A_tr': a_tr.astype('float32'), 'A_va': a_va.astype('float32'),
        'A_te': a_te.astype('float32'),
        'n_fitur': a_tr.shape[1],
    }


class MLPBaseline(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d, 32), nn.ReLU(),
            nn.Linear(32, 16), nn.ReLU(),
            nn.Linear(16, 1),
        )

    def forward(self, x):
        return self.net(x)


class MLPRegularized(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d, 64), nn.BatchNorm1d(64), nn.ReLU(),
            nn.Dropout(0.40),
            nn.Linear(64, 32), nn.BatchNorm1d(32), nn.ReLU(),
            nn.Dropout(0.30),
            nn.Linear(32, 1),
        )

    def forward(self, x):
        return self.net(x)


def hitung_metrik(y, p, t):
    pred = (np.asarray(p) >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {
        'threshold': float(t), 'tp': int(tp), 'tn': int(tn),
        'fp': int(fp), 'fn': int(fn),
        'accuracy': float(accuracy_score(y, pred)),
        'precision': float(precision_score(y, pred, zero_division=0)),
        'recall': float(recall_score(y, pred, zero_division=0)),
        'f1': float(f1_score(y, pred, zero_division=0)),
        'macro_f1': float(f1_score(y, pred, average='macro', zero_division=0)),
        'roc_auc': float(roc_auc_score(y, p)),
        'pr_auc': float(average_precision_score(y, p)),
        'log_loss': float(log_loss(y, np.clip(p, 1e-9, 1 - 1e-9))),
        'alarm': int(pred.sum()),
    }


def pilih_ambang(y, p):
    kandidat = np.round(np.arange(0.02, 0.99, 0.01), 2)
    terbaik, baris = 0.5, None
    for t in kandidat:
        m = hitung_metrik(y, p, t)
        f2 = (5 * m['precision'] * m['recall'] /
              (4 * m['precision'] + m['recall'] + 1e-12))
        if baris is None or f2 > baris[0] or (
                abs(f2 - baris[0]) < 1e-9 and m['precision'] > baris[1]):
            baris = (f2, m['precision'], float(t))
            terbaik = float(t)
    return terbaik


def latih(model, data, varian, seed, epoch_maks, patience, optimizer,
          lr, wd):
    set_seed(seed)
    x_tr = torch.tensor(data['A_tr'])
    y_tr = torch.tensor(data['y_tr'], dtype=torch.float32).view(-1, 1)
    x_va = torch.tensor(data['A_va'])
    y_va = torch.tensor(data['y_va'], dtype=torch.float32).view(-1, 1)
    ds = TensorDataset(x_tr, y_tr)
    dl = DataLoader(ds, batch_size=8, shuffle=True,
                    generator=torch.Generator().manual_seed(seed))
    n_pos = float(y_tr.sum())
    n_neg = float(len(y_tr) - n_pos)
    kriteria = nn.BCEWithLogitsLoss(
        pos_weight=torch.tensor([n_neg / n_pos]))
    if optimizer == 'adam':
        opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)

    riwayat = []
    terbaik = -float('inf')
    bobot = copy.deepcopy(model.state_dict())
    epoch_terbaik = 0
    sabar = 0
    mulai = time.perf_counter()
    for ep in range(1, epoch_maks + 1):
        model.train()
        total = 0.0
        for xb, yb in dl:
            opt.zero_grad()
            loss = kriteria(model(xb), yb)
            loss.backward()
            opt.step()
            total += float(loss.item()) * len(xb)
        latih_loss = total / len(ds)
        model.eval()
        with torch.no_grad():
            logit_va = model(x_va)
            val_loss = float(kriteria(logit_va, y_va).item())
            p_va = torch.sigmoid(logit_va).numpy().ravel()
        pred = (p_va >= 0.5).astype(int)
        f1_va = f1_score(data['y_va'], pred, average='macro', zero_division=0)
        pr_va = average_precision_score(data['y_va'], p_va)
        riwayat.append({'epoch': ep, 'train_loss': latih_loss,
                        'val_loss': val_loss, 'val_macro_f1': float(f1_va),
                        'val_pr_auc': float(pr_va)})
        skor = pr_va - 0.01 * val_loss
        if skor > terbaik + 1e-5:
            terbaik = skor
            bobot = copy.deepcopy(model.state_dict())
            epoch_terbaik = ep
            sabar = 0
        else:
            sabar += 1
            if patience and sabar >= patience:
                break
    durasi = time.perf_counter() - mulai
    model.load_state_dict(bobot)
    model.eval()
    with torch.no_grad():
        p_va = torch.sigmoid(model(torch.tensor(data['A_va']))).numpy().ravel()
        p_te = torch.sigmoid(model(torch.tensor(data['A_te']))).numpy().ravel()
    return {'riwayat': riwayat, 'p_val': p_va, 'p_test': p_te,
            'waktu': durasi, 'epoch_terbaik': epoch_terbaik,
            'epoch_berhenti': len(riwayat), 'val_loss_terbaik': terbaik,
            'bobot': copy.deepcopy(model.state_dict())}


def jalankan_varian(nama, kelas, data, seeds, epoch_maks, patience,
                    optimizer, lr, wd):
    hasil = []
    for s in seeds:
        set_seed(s)
        model = kelas(data['n_fitur'])
        h = latih(model, data, nama, s, epoch_maks, patience, optimizer, lr, wd)
        t = pilih_ambang(data['y_va'], h['p_val'])
        m = hitung_metrik(data['y_test'], h['p_test'], t)
        hasil.append({'seed': s, 'metrik': m, 'waktu': h['waktu'],
                      'epoch_terbaik': h['epoch_terbaik'],
                      'epoch_berhenti': h['epoch_berhenti'],
                      'riwayat': h['riwayat'], 'p_test': h['p_test'],
                      'p_val': h['p_val']})
        print(f"  seed {s}: F1m {m['macro_f1']:.4f} R {m['recall']:.3f} "
              f"PR {m['pr_auc']:.3f} ROC {m['roc_auc']:.3f} "
              f"epoch {h['epoch_terbaik']}/{h['epoch_berhenti']} "
              f"{h['waktu']:.2f}s")
    set_seed(SEEDS[0])
    model = kelas(data['n_fitur'])
    h = latih(model, data, nama, SEEDS[0], epoch_maks, patience, optimizer,
              lr, wd)
    torch.save(h['bobot'], HASIL / f'model_{nama}.pt')
    return hasil


def rata(hasil, kunci):
    v = [h['metrik'][kunci] for h in hasil]
    return float(np.mean(v)), float(np.std(v))


def main():
    data = siapkan_fitur()
    print('Fitur setelah encoding:', data['n_fitur'])
    print('Train/Val/Test:', len(data['y_tr']), len(data['y_va']),
          len(data['y_test']))
    print('Positif train/val/test:', int(data['y_tr'].sum()),
          int(data['y_va'].sum()), int(data['y_test'].sum()))

    print('MLP Baseline...')
    base = jalankan_varian('baseline', MLPBaseline, data, SEEDS,
                           epoch_maks=80, patience=None, optimizer='adam',
                           lr=3e-4, wd=0.0)
    print('MLP Regularized...')
    reg = jalankan_varian('reguler', MLPRegularized, data, SEEDS,
                          epoch_maks=200, patience=20, optimizer='adamw',
                          lr=3e-4, wd=1e-3)

    # ---------- pembanding classical ML ----------
    fitur = FiturNotaris().fit(data['X_tr'])
    prep = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')),
                          ('scale', StandardScaler())]), NUM),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore',
                                                   sparse_output=False))]),
         CAT),
    ], remainder='drop')
    pipe = Pipeline([('fitur', fitur), ('prep', prep),
                     ('model', DecisionTreeClassifier(
                         criterion='gini', max_depth=6, min_samples_leaf=3,
                         min_samples_split=16, ccp_alpha=0.0035355,
                         max_features='log2', random_state=SEED))])
    t0 = time.perf_counter()
    pipe.fit(data['X_tr'], data['y_tr'])
    waktu_dt108 = time.perf_counter() - t0
    p_va = pipe.predict_proba(data['X_va'])[:, 1]
    p_te = pipe.predict_proba(data['X_test'])[:, 1]
    t_dt = pilih_ambang(data['y_va'], p_va)
    dt108 = hitung_metrik(data['y_test'], p_te, t_dt)

    # DT UTS: dilatih pada 135 data, ambang 0,05 (hasil OOF Tugas 06)
    fitur2 = FiturNotaris().fit(data['X_tr'].pipe(
        lambda d: pd.concat([d, data['X_va']])))
    X135 = pd.concat([data['X_tr'], data['X_va']])
    y135 = np.concatenate([data['y_tr'], data['y_va']])
    prep2 = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')),
                          ('scale', StandardScaler())]), NUM),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore',
                                                   sparse_output=False))]),
         CAT),
    ], remainder='drop')
    pipe2 = Pipeline([('fitur', fitur2), ('prep', prep2),
                      ('model', DecisionTreeClassifier(
                          criterion='gini', max_depth=6, min_samples_leaf=3,
                          min_samples_split=16, ccp_alpha=0.0035355,
                          max_features='log2', random_state=SEED))])
    t0 = time.perf_counter()
    pipe2.fit(X135, y135)
    waktu_dt135 = time.perf_counter() - t0
    p135 = pipe2.predict_proba(data['X_test'])[:, 1]
    dt135 = hitung_metrik(data['y_test'], p135, 0.05)

    # ---------- ringkasan ----------
    def ringkas(hasil, waktu_manual=None):
        out = {}
        for k in ['accuracy', 'macro_f1', 'f1', 'precision', 'recall',
                  'roc_auc', 'pr_auc', 'log_loss', 'threshold', 'tp', 'tn',
                  'fp', 'fn', 'alarm']:
            m, s = rata(hasil, k)
            out[k] = m
            out[k + '_std'] = s
        out['waktu'] = float(np.mean([h['waktu'] for h in hasil]))
        out['waktu_std'] = float(np.std([h['waktu'] for h in hasil]))
        out['epoch_terbaik'] = float(np.mean([h['epoch_terbaik'] for h in hasil]))
        out['epoch_berhenti'] = float(np.mean([h['epoch_berhenti'] for h in hasil]))
        return out

    def ensemble(hasil):
        p_va = np.mean([h['p_val'] for h in hasil], axis=0)
        p_te = np.mean([h['p_test'] for h in hasil], axis=0)
        t = pilih_ambang(data['y_va'], p_va)
        m = hitung_metrik(data['y_test'], p_te, t)
        m['waktu'] = float(np.sum([h['waktu'] for h in hasil]))
        return m

    ens_base = ensemble(base)
    ens_reg = ensemble(reg)

    hasil = {
        'ensemble_baseline': ens_base,
        'ensemble_reguler': ens_reg,
        'dataset': {
            'n': int(len(data['y'])), 'n_fitur': int(data['n_fitur']),
            'n_train': int(len(data['y_tr'])),
            'n_val': int(len(data['y_va'])),
            'n_test': int(len(data['y_test'])),
            'positif_train': int(data['y_tr'].sum()),
            'positif_val': int(data['y_va'].sum()),
            'positif_test': int(data['y_test'].sum()),
            'pos_weight': float((len(data['y_tr']) - data['y_tr'].sum()) /
                                data['y_tr'].sum()),
        },
        'per_seed_baseline': [
            {'seed': h['seed'], **h['metrik']} for h in base],
        'per_seed_reguler': [
            {'seed': h['seed'], **h['metrik']} for h in reg],
        'mlp_baseline': ringkas(base),
        'mlp_reguler': ringkas(reg),
        'dt_uts_135': dt135,
        'dt_108': dt108,
        'waktu_dt_135': waktu_dt135,
        'waktu_dt_108': waktu_dt108,
    }
    (HASIL / 'metrik.json').write_text(
        json.dumps(hasil, indent=2, ensure_ascii=False), encoding='utf-8')

    for nama, h in [('baseline', base), ('reguler', reg)]:
        pd.DataFrame(h[0]['riwayat']).to_csv(
            HASIL / f'learning_curve_{nama}.csv', index=False)

    # ---------- grafik learning curve ----------
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.6), sharey=False)
    for i, (judul, h, warna) in enumerate([
            ('(a) MLP Baseline', base, MERAH),
            ('(b) MLP Regularized', reg, BIRU)]):
        r = pd.DataFrame(h[0]['riwayat'])
        ax[i].plot(r['epoch'], r['train_loss'], color=warna, lw=1.6,
                   label='Train loss')
        ax[i].plot(r['epoch'], r['val_loss'], color=warna, lw=1.6,
                   ls='--', label='Validation loss')
        ep = int(h[0]['epoch_terbaik'])
        ax[i].axvline(ep, color=ABU, ls=':', lw=1.2,
                      label=f'Bobot terbaik (epoch {ep})')
        ax[i].set_title(judul)
        ax[i].set_xlabel('Epoch')
        ax[i].set_ylabel('BCE loss')
        ax[i].legend(fontsize=7, frameon=False)
        ax[i].spines[['top', 'right']].set_visible(False)
        ax[i].grid(alpha=0.18)
    fig.tight_layout()
    fig.savefig(GAMBAR / 'learning_curve.png', bbox_inches='tight',
                facecolor='white')
    plt.close(fig)

    # ---------- confusion matrix varian terbaik ----------
    f1s = [h['metrik']['macro_f1'] for h in reg]
    idx = int(np.argsort(f1s)[len(f1s) // 2])
    p_reg = reg[idx]['p_test']
    t_reg = reg[idx]['metrik']['threshold']
    print('CM memakai seed', reg[idx]['seed'], 'F1m', f1s[idx])
    print('Ensemble baseline:', {k: round(ens_base[k], 4) for k in ['macro_f1','recall','roc_auc','pr_auc','threshold']})
    print('Ensemble reguler :', {k: round(ens_reg[k], 4) for k in ['macro_f1','recall','roc_auc','pr_auc','threshold']})
    pred = (p_reg >= t_reg).astype(int)
    cm = confusion_matrix(data['y_test'], pred, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    im = ax.imshow(cm, cmap='Blues')
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha='center', va='center',
                    fontsize=15, color='white' if cm[i, j] > cm.max() / 2
                    else '#1f2933')
    ax.set_xticks([0, 1])
    ax.set_xticklabels(['Tepat waktu', 'Terlambat'])
    ax.set_yticks([0, 1])
    ax.set_yticklabels(['Tepat waktu', 'Terlambat'])
    ax.set_xlabel('Prediksi')
    ax.set_ylabel('Aktual')
    ax.set_title(f'MLP Regularized — ambang {t_reg:.2f}')
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(GAMBAR / 'confusion_matrix.png', bbox_inches='tight',
                facecolor='white')
    plt.close(fig)

    # ---------- grafik perbandingan ----------
    label = ['DT UTS\n(135 train)', 'DT retrain\n(108 train)',
             'MLP\nBaseline', 'MLP\nRegularized']
    f1m = [dt135['macro_f1'], dt108['macro_f1'],
           ens_base['macro_f1'], ens_reg['macro_f1']]
    rec = [dt135['recall'], dt108['recall'],
           ens_base['recall'], ens_reg['recall']]
    pr = [dt135['pr_auc'], dt108['pr_auc'],
          ens_base['pr_auc'], ens_reg['pr_auc']]
    x = np.arange(len(label))
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    ax.bar(x - 0.26, f1m, 0.26, label='Macro F1', color=BIRU)
    ax.bar(x, rec, 0.26, label='Recall terlambat', color=MERAH)
    ax.bar(x + 0.26, pr, 0.26, label='PR-AUC', color=HIJAU)
    ax.set_xticks(x)
    ax.set_xticklabels(label, fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_ylabel('Skor')
    ax.legend(fontsize=7, frameon=False, ncol=3)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=0.18)
    fig.tight_layout()
    fig.savefig(GAMBAR / 'perbandingan.png', bbox_inches='tight',
                facecolor='white')
    plt.close(fig)

    print(json.dumps({k: v for k, v in hasil.items()
                      if k in ('mlp_baseline', 'mlp_reguler')},
                     indent=1)[:1200])
    print('Selesai.')


if __name__ == '__main__':
    main()
