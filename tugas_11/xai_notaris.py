#!/usr/bin/env python3
"""XAI Tugas 11 Kelompok 02 — SHAP + LIME pada Decision Tree UTS.

Model pemenang: Decision Tree tuned (Macro F1 test 0,378) dari Proposal UTS /
Tugas 06. Pipeline preprocessing dan split test identik dengan UTS.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer
from PIL import Image, ImageDraw, ImageFont
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             f1_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
HASIL = BASE / 'hasil'
GAMBAR = BASE / 'gambar'
for p in (HASIL, GAMBAR):
    p.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROYEK / 'eksperimen_tugas_06'))
from fitur_notaris import CAT, NUM, FiturNotaris  # noqa: E402

SEED = 42
THRESHOLD = 0.05
DATA = PROYEK / 'data' / 'berkas_notaris_terisi (2).csv'
BIRU = '#245a81'
MERAH = '#bd493f'
ABU = '#697684'

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9,
                     'figure.dpi': 300})


def muat():
    raw = pd.read_csv(DATA)
    masuk = pd.to_datetime(raw['tgl_masuk'])
    selesai = pd.to_datetime(raw['tgl_selesai'])
    raw['durasi_hari'] = (selesai - masuk).dt.days
    raw['terlambat'] = (raw['durasi_hari'] > raw['sla_hari']).astype(int)
    y = raw['terlambat'].to_numpy()
    X = raw.drop(columns=['terlambat'])
    return raw, X, y


def rapikan(nama):
    n = nama.split('__', 1)[-1]
    n = n.replace('kategori_akta_', 'Akta: ').replace('hari_masuk_', 'Hari: ')
    n = n.replace('_', ' ')
    return n


def main():
    raw, X, y = muat()
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED)

    fitur = FiturNotaris().fit(X_tr)
    prep = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')),
                          ('scale', StandardScaler())]), NUM),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore',
                                                   sparse_output=False))]),
         CAT),
    ], remainder='drop')
    model = DecisionTreeClassifier(
        criterion='gini', max_depth=6, min_samples_leaf=3,
        min_samples_split=16, ccp_alpha=0.0035355, max_features='log2',
        random_state=SEED)
    pipe = Pipeline([('fitur', fitur), ('prep', prep), ('model', model)])
    pipe.fit(X_tr, y_tr)

    f_tr = fitur.transform(X_tr)
    f_te = fitur.transform(X_te)
    A_tr = prep.transform(f_tr)
    A_te = prep.transform(f_te)
    names = [rapikan(n) for n in prep.get_feature_names_out()]
    p_te = pipe.predict_proba(X_te)[:, 1]
    pred = (p_te >= THRESHOLD).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_te, pred, labels=[0, 1]).ravel()
    print('TP/FN/FP/TN', tp, fn, fp, tn)

    # indeks kasus
    idx_tp = int(np.argmax(np.where((y_te == 1) & (pred == 1), p_te, -1)))
    kandidat_fn = np.where((y_te == 1) & (pred == 0))[0]
    idx_fn = int(kandidat_fn[np.argmax(p_te[kandidat_fn])]) if len(kandidat_fn) else None
    idx_fp = int(np.argmax(np.where((y_te == 0) & (pred == 1), p_te, -1)))

    # SHAP
    explainer = shap.TreeExplainer(pipe.named_steps['model'])
    sv = explainer(A_te)
    if sv.values.ndim == 3:
        bv = np.asarray(sv.base_values)
        bv = bv[:, 1] if bv.ndim == 2 else bv
        sv = shap.Explanation(values=sv.values[:, :, 1], base_values=bv,
                              data=sv.data, feature_names=names)
    else:
        sv.feature_names = names
    vals = np.asarray(sv.values)
    mean_abs = np.abs(vals).mean(axis=0)
    urut = np.argsort(mean_abs)[::-1]

    top = []
    for r, j in enumerate(urut[:10], 1):
        kol = A_te[:, j]
        unik = np.unique(kol)
        if set(np.round(unik, 6)).issubset({0.0, 1.0}) and len(unik) == 2:
            rata1 = float(vals[kol == 1, j].mean()) if (kol == 1).any() else 0.0
            rata0 = float(vals[kol == 0, j].mean()) if (kol == 0).any() else 0.0
            arah = ('Aktif (nilai 1) menaikkan risiko' if rata1 > rata0
                    else 'Aktif (nilai 1) menurunkan risiko')
        else:
            arah = ('Nilai tinggi menaikkan risiko'
                    if np.corrcoef(kol, vals[:, j])[0, 1] > 0
                    else 'Nilai tinggi menurunkan risiko')
        top.append({'rank': r, 'fitur': names[j],
                    'mean_abs_shap': float(mean_abs[j]), 'arah': arah})
    share_top = float(mean_abs[urut[0]] / mean_abs.sum())

    def kelompok(nama):
        if nama.startswith('Akta:'):
            return 'Kategori akta'
        if nama.startswith('Hari:'):
            return 'Hari masuk'
        if 'bulan' in nama:
            return 'Siklus bulan'
        if nama in ('sla hari', 'antrean berjalan', 'jumlah penghadap',
                    'ada rups'):
            return 'Beban kerja'
        return 'Lainnya'

    grup = {}
    for j, n in enumerate(names):
        grup.setdefault(kelompok(n), 0.0)
        grup[kelompok(n)] += float(mean_abs[j])

    # beeswarm
    plt.figure(figsize=(8.4, 5.4))
    shap.summary_plot(vals, A_te, feature_names=names, max_display=10,
                      show=False)
    plt.title('SHAP Beeswarm — Decision Tree UTS (34 berkas uji)', fontsize=10,
              fontweight='bold')
    plt.tight_layout()
    plt.savefig(GAMBAR / '01_beeswarm.png', dpi=300, bbox_inches='tight',
                facecolor='white')
    plt.close('all')

    # mean |SHAP|
    plt.figure(figsize=(8.4, 4.8))
    shap.summary_plot(vals, A_te, feature_names=names, plot_type='bar',
                      max_display=10, show=False)
    plt.title('Mean |SHAP| — 10 fitur paling berpengaruh', fontsize=10,
              fontweight='bold')
    plt.tight_layout()
    plt.savefig(GAMBAR / '02_mean_shap.png', dpi=300, bbox_inches='tight',
                facecolor='white')
    plt.close('all')

    # LIME
    lime_exp = LimeTabularExplainer(
        A_tr, feature_names=names, class_names=['Tepat waktu', 'Terlambat'],
        mode='classification', random_state=SEED, discretize_continuous=True)
    kasus = [('TP', idx_tp), ('FN', idx_fn), ('FP', idx_fp)]
    detail = []
    for label, idx in kasus:
        if idx is None:
            continue
        # waterfall
        plt.figure(figsize=(8.0, 4.6))
        shap.plots.waterfall(sv[idx], max_display=8, show=False)
        plt.title(f'SHAP Waterfall — {label} {X_te.iloc[idx]["id_berkas"]}',
                  fontsize=9, fontweight='bold')
        plt.tight_layout()
        wf = GAMBAR / f'wf_{label}.png'
        plt.savefig(wf, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close('all')
        # lime
        exp = lime_exp.explain_instance(
            A_te[idx], pipe.named_steps['model'].predict_proba,
            num_features=8, num_samples=3000)
        fig = exp.as_pyplot_figure()
        fig.set_size_inches(8.0, 4.6)
        fig.suptitle(f'LIME — {label} {X_te.iloc[idx]["id_berkas"]}',
                     fontsize=9, fontweight='bold')
        fig.tight_layout()
        lf = GAMBAR / f'lime_{label}.png'
        fig.savefig(lf, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close('all')

        # gabung
        a = Image.open(wf).convert('RGB')
        b = Image.open(lf).convert('RGB')
        h = max(a.height, b.height)
        a = a.resize((int(a.width * h / a.height), h))
        b = b.resize((int(b.width * h / b.height), h))
        kanvas = Image.new('RGB', (a.width + b.width + 30, h + 40), 'white')
        kanvas.paste(a, (0, 40))
        kanvas.paste(b, (a.width + 30, 40))
        d = ImageDraw.Draw(kanvas)
        try:
            font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 28)
        except Exception:
            font = ImageFont.load_default()
        d.text((10, 6), '(A) SHAP Waterfall', fill='#1f2933', font=font)
        d.text((a.width + 40, 6), '(B) LIME', fill='#1f2933', font=font)
        kanvas.save(GAMBAR / f'kasus_{label}.png')

        shap_top = [(names[j], float(vals[idx, j])) for j in
                    np.argsort(np.abs(vals[idx]))[::-1][:3]]
        lime_top = [(f, w) for f, w in exp.as_list()[:3]]
        detail.append({
            'kasus': label, 'id': str(X_te.iloc[idx]['id_berkas']),
            'prob': float(p_te[idx]), 'aktual': int(y_te[idx]),
            'pred': int(pred[idx]), 'shap_top3': shap_top,
            'lime_top3': lime_top,
            'fitur': {
                'sla_hari': int(X_te.iloc[idx]['sla_hari']),
                'jumlah_penghadap': int(X_te.iloc[idx]['jumlah_penghadap']),
                'kategori_akta': str(X_te.iloc[idx]['kategori_akta']),
                'tgl_masuk': str(X_te.iloc[idx]['tgl_masuk']),
                'durasi_hari': int(raw.loc[X_te.index[idx], 'durasi_hari']),
            }})

    hasil = {
        'metrik': {'tp': int(tp), 'fn': int(fn), 'fp': int(fp), 'tn': int(tn),
                   'macro_f1': float(f1_score(y_te, pred, average='macro')),
                   'roc_auc': float(roc_auc_score(y_te, p_te)),
                   'pr_auc': float(average_precision_score(y_te, p_te)),
                   'threshold': THRESHOLD},
        'top_fitur': top,
        'share_top1': share_top,
        'grup': {k: round(v, 4) for k, v in
                 sorted(grup.items(), key=lambda x: -x[1])},
        'kasus': detail,
        'n_test': int(len(y_te)),
        'base_value': float(np.asarray(sv.base_values).ravel()[0]),
    }
    (HASIL / 'xai.json').write_text(
        json.dumps(hasil, indent=2, ensure_ascii=False), encoding='utf-8')
    pd.DataFrame({'fitur': names, 'mean_abs_shap': mean_abs}).sort_values(
        'mean_abs_shap', ascending=False).to_csv(
        HASIL / 'mean_shap.csv', index=False)
    print(json.dumps(hasil['metrik'], indent=1))
    print('Top:', [(t['fitur'], round(t['mean_abs_shap'], 4)) for t in top[:5]])
    print('share top1', round(share_top, 3))
    for k in detail:
        print(k['kasus'], k['id'], 'p', round(k['prob'], 3),
              'SHAP', k['shap_top3'], 'LIME', [x[0] for x in k['lime_top3']])


if __name__ == '__main__':
    main()
