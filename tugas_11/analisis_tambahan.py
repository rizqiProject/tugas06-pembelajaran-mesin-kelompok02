#!/usr/bin/env python3
"""Analisis tambahan Tugas 11: agregasi grup, stabilitas LIME, rincian error."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
sys.path.insert(0, str(BASE))
import xai_notaris as X  # noqa: E402

HASIL = BASE / 'hasil'
GAMBAR = BASE / 'gambar'
SEED = 42
THRESHOLD = 0.05
BIRU = '#245a81'
MERAH = '#bd493f'
HIJAU = '#2f7d5c'
ABU = '#697684'


def dasar(nama):
    return re.split(r'\s*[<>]=?\s*', nama)[0].strip()


def kelompok(nama):
    if nama.startswith('Akta:'):
        return 'Kategori akta'
    if nama.startswith('Hari:'):
        return 'Hari masuk'
    if 'bulan' in nama:
        return 'Siklus bulan'
    return 'Beban kerja'


def main():
    raw, Xd, y = X.muat()
    Xtr, Xte, ytr, yte = train_test_split(
        Xd, y, test_size=0.20, stratify=y, random_state=SEED)
    fitur = X.FiturNotaris().fit(Xtr)
    prep = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')),
                          ('scale', StandardScaler())]), X.NUM),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore',
                                                   sparse_output=False))]),
         X.CAT),
    ], remainder='drop')
    model = DecisionTreeClassifier(
        criterion='gini', max_depth=6, min_samples_leaf=3,
        min_samples_split=16, ccp_alpha=0.0035355, max_features='log2',
        random_state=SEED)
    pipe = Pipeline([('fitur', fitur), ('prep', prep), ('model', model)])
    pipe.fit(Xtr, ytr)
    A_tr = prep.transform(fitur.transform(Xtr))
    A_te = prep.transform(fitur.transform(Xte))
    names = [X.rapikan(n) for n in prep.get_feature_names_out()]
    p = pipe.predict_proba(Xte)[:, 1]
    pred = (p >= THRESHOLD).astype(int)
    tree = pipe.named_steps['model']

    # ---- agregasi grup
    explainer = shap.TreeExplainer(tree)
    sv = explainer(A_te)
    vals = sv.values[:, :, 1] if sv.values.ndim == 3 else sv.values
    mean_abs = np.abs(vals).mean(axis=0)
    grup = {}
    for j, n in enumerate(names):
        grup[kelompok(n)] = grup.get(kelompok(n), 0.0) + float(mean_abs[j])
    urut = sorted(grup.items(), key=lambda x: -x[1])

    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    label = [k for k, _ in urut]
    nilai = [v for _, v in urut]
    warna = [BIRU if v > 0 else MERAH for v in nilai]
    warna[-1] = MERAH
    b = ax.barh(label[::-1], nilai[::-1], color=warna[::-1], height=0.55)
    for bar, v in zip(b, nilai[::-1]):
        ax.text(v + 0.002, bar.get_y() + bar.get_height() / 2,
                f'{v:.4f}'.replace('.', ','), va='center', fontsize=8)
    ax.set_xlabel('Total mean |SHAP| per kelompok fitur')
    ax.set_title('Kontribusi kelompok fitur: beban kerja nol persen',
                 fontsize=10, fontweight='bold')
    ax.set_xlim(0, max(nilai) * 1.25)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x', alpha=0.18)
    fig.tight_layout()
    fig.savefig(GAMBAR / '03_grup_shap.png', dpi=300, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)

    # ---- leaf info untuk tiga kasus
    idx = {}
    idx['TP'] = int(np.argmax(np.where((yte == 1) & (pred == 1), p, -1)))
    kfn = np.where((yte == 1) & (pred == 0))[0]
    idx['FN'] = int(kfn[np.argmax(p[kfn])])
    idx['FP'] = int(np.argmax(np.where((yte == 0) & (pred == 1), p, -1)))
    leaf = {}
    for k, i in idx.items():
        node = int(tree.apply(A_te[i:i + 1])[0])
        n_node = int(tree.tree_.n_node_samples[node])
        nilai = tree.tree_.value[node][0]
        prop = float(nilai[1] / nilai.sum())
        leaf[k] = {
            'leaf': node, 'n_node': n_node,
            'positif': int(round(prop * n_node)),
            'negatif': int(round((1 - prop) * n_node)),
            'prob': prop,
        }

    # ---- rincian error per kategori
    kat = Xte['kategori_akta'].to_numpy()
    rincian = []
    for k in sorted(set(kat)):
        m = kat == k
        if not m.any():
            continue
        tn, fp, fn, tp = confusion_matrix(yte[m], pred[m],
                                          labels=[0, 1]).ravel()
        rincian.append({'kategori': k, 'n': int(m.sum()), 'tp': int(tp),
                        'tn': int(tn), 'fp': int(fp), 'fn': int(fn)})
    rincian.sort(key=lambda r: (-r['fp'], -r['n']))

    # ---- stabilitas LIME
    lime_exp = LimeTabularExplainer(
        A_tr, feature_names=names, class_names=['Tepat', 'Terlambat'],
        mode='classification', random_state=SEED, discretize_continuous=True)
    stabilitas = []
    for k, i in idx.items():
        tops = []
        for seed in [42, 7, 2024]:
            le = LimeTabularExplainer(
                A_tr, feature_names=names, class_names=['Tepat', 'Terlambat'],
                mode='classification', random_state=seed,
                discretize_continuous=True)
            exp = le.explain_instance(
                A_te[i], tree.predict_proba, num_features=5,
                num_samples=1500)
            fitur_top = [dasar(f) for f, _ in exp.as_list()[:5]]
            tops.append(set(fitur_top))
        irisan = len(set.intersection(*tops))
        stabilitas.append({'kasus': k, 'seed_42': sorted(tops[0]),
                           'seed_7': sorted(tops[1]),
                           'seed_2024': sorted(tops[2]),
                           'irisan_3_seed': irisan})

    # ---- kesepakatan global SHAP vs LIME top-5 (10 sampel)
    jaccard = []
    for i in range(min(6, len(yte))):
        exp = lime_exp.explain_instance(A_te[i], tree.predict_proba,
                                        num_features=5, num_samples=1200)
        lime_set = {dasar(f) for f, _ in exp.as_list()[:5]}
        shap_set = {names[j] for j in np.argsort(np.abs(vals[i]))[::-1][:5]}
        jaccard.append(len(lime_set & shap_set) / len(lime_set | shap_set))

    hasil = {
        'grup': {k: round(v, 4) for k, v in urut},
        'leaf': leaf,
        'rincian_kategori': rincian,
        'stabilitas_lime': stabilitas,
        'jaccard_top5_rata': float(np.mean(jaccard)),
        'jaccard_top5_min': float(np.min(jaccard)),
        'jaccard_top5_max': float(np.max(jaccard)),
        'n_sampel_jaccard': len(jaccard),
    }
    (HASIL / 'tambahan.json').write_text(
        json.dumps(hasil, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(hasil, indent=1, ensure_ascii=False)[:2500])


if __name__ == '__main__':
    main()
