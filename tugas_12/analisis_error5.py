#!/usr/bin/env python3
"""Lima kasus error kritis + SHAP/LIME untuk Tugas 12."""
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
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
sys.path.insert(0, str(PROYEK / 'eksperimen_tugas_06'))
from fitur_notaris import CAT, NUM, FiturNotaris  # noqa: E402

HASIL = BASE / 'hasil'
GAMBAR = BASE / 'gambar'
for p in (HASIL, GAMBAR):
    p.mkdir(parents=True, exist_ok=True)
SEED = 42
THR = 0.05
DATA = PROYEK / 'data' / 'berkas_notaris_terisi (2).csv'


def rapikan(n):
    n = n.split('__', 1)[-1]
    return (n.replace('kategori_akta_', 'Akta: ').replace('hari_masuk_', 'Hari: ')
            .replace('_', ' '))


def main():
    raw = pd.read_csv(DATA)
    masuk = pd.to_datetime(raw['tgl_masuk'])
    selesai = pd.to_datetime(raw['tgl_selesai'])
    raw['durasi_hari'] = (selesai - masuk).dt.days
    raw['terlambat'] = (raw['durasi_hari'] > raw['sla_hari']).astype(int)
    y = raw['terlambat'].to_numpy()
    X = raw.drop(columns=['terlambat'])
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED)

    fitur = FiturNotaris().fit(Xtr)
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
    pipe.fit(Xtr, ytr)
    A_tr = prep.transform(fitur.transform(Xtr))
    A_te = prep.transform(fitur.transform(Xte))
    names = [rapikan(n) for n in prep.get_feature_names_out()]
    p = pipe.predict_proba(Xte)[:, 1]
    pred = (p >= THR).astype(int)
    sv = shap.TreeExplainer(model)(A_te)
    if sv.values.ndim == 3:
        bv = np.asarray(sv.base_values)
        bv = bv[:, 1] if bv.ndim == 2 else bv
        sv = shap.Explanation(values=sv.values[:, :, 1], base_values=bv,
                              data=sv.data, feature_names=names)
    vals = np.asarray(sv.values)

    ids = ['BRK_0167', 'BRK_0001', 'BRK_0075', 'BRK_0145', 'BRK_0017']
    label = ['TP', 'FN1', 'FN2', 'FP1', 'FP2']
    lime_exp = LimeTabularExplainer(
        A_tr, feature_names=names, class_names=['Tepat', 'Terlambat'],
        mode='classification', random_state=SEED, discretize_continuous=True)
    detail = []
    for lab, bid in zip(label, ids):
        idx = int(np.where(Xte['id_berkas'].to_numpy() == bid)[0][0])
        wf = GAMBAR / f'wf_{lab}.png'
        plt.figure(figsize=(8.0, 4.6))
        shap.plots.waterfall(sv[idx], max_display=8, show=False)
        plt.title(f'SHAP Waterfall — {lab} {bid}', fontsize=9,
                  fontweight='bold')
        plt.tight_layout()
        plt.savefig(wf, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close('all')
        exp = lime_exp.explain_instance(
            A_te[idx], model.predict_proba, num_features=8, num_samples=3000)
        fig = exp.as_pyplot_figure()
        fig.set_size_inches(8.0, 4.6)
        fig.suptitle(f'LIME — {lab} {bid}', fontsize=9, fontweight='bold')
        fig.tight_layout()
        lf = GAMBAR / f'lime_{lab}.png'
        fig.savefig(lf, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close('all')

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
            font = ImageFont.truetype(
                '/System/Library/Fonts/Supplemental/Arial Bold.ttf', 28)
        except Exception:
            font = ImageFont.load_default()
        d.text((10, 6), '(A) SHAP Waterfall', fill='#1f2933', font=font)
        d.text((a.width + 40, 6), '(B) LIME', fill='#1f2933', font=font)
        kanvas.save(GAMBAR / f'err_{lab}.png')

        shap_top = [(names[j], float(vals[idx, j])) for j in
                    np.argsort(np.abs(vals[idx]))[::-1][:3]]
        lime_top = [(f, float(w)) for f, w in exp.as_list()[:3]]
        detail.append({
            'label': lab, 'id': bid, 'prob': float(p[idx]),
            'aktual': int(yte[idx]), 'pred': int(pred[idx]),
            'shap_top3': shap_top, 'lime_top3': lime_top,
            'sla': int(Xte.iloc[idx]['sla_hari']),
            'durasi': int(raw.loc[Xte.index[idx], 'durasi_hari']),
            'kategori': str(Xte.iloc[idx]['kategori_akta']),
            'masuk': str(Xte.iloc[idx]['tgl_masuk']),
        })
        print(lab, bid, round(p[idx], 3), shap_top[:2],
              [x[0] for x in lime_top])

    (HASIL / 'error5.json').write_text(
        json.dumps(detail, indent=2, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
