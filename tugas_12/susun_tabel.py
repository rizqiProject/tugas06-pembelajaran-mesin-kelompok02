#!/usr/bin/env python3
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

B=Path(__file__).resolve().parent; P=B.parent
H=json.loads((B/'hasil/final.json').read_text())
A=json.loads((P/'proposal_uts/hasil/analisis_proposal.json').read_text())
D=json.loads((P/'eksperimen_tugas_06/hasil/data/metrik_test_terpilih.json').read_text())
M=json.loads((P/'tugas_10/hasil/metrik.json').read_text())
lat={x['model']:x['latency_ms'] for x in H}
lat_e={x['model']:x['latency_e2e_ms'] for x in H}
base={x['model']:x['test'] for x in A['model_baseline']}

def row(nama, key_lat, m, cat, note):
    return {'model':nama,'kategori':cat,'accuracy':m['accuracy'],
            'macro_f1':m['macro_f1'],'recall':m['recall'],
            'roc_auc':m['roc_auc'],'pr_auc':m.get('pr_auc', m.get('average_precision')),
            'latency_ms':lat[key_lat],'latency_e2e_ms':lat_e[key_lat],'catatan':note}

rows=[
 row('Logistic Regression — Baseline UTS','Logistic Regression (Baseline UTS)',base['Logistic Regression (Baseline)'],'Classical ML','Baseline linier; recall 0 pada ambang 0,50'),
 row('Decision Tree default — Baseline UTS','Decision Tree default (Baseline UTS)',base['Decision Tree (Baseline)'],'Classical ML','Baseline pohon; belum dipangkas'),
 row('Decision Tree tuned — Best Classical UTS','Decision Tree tuned (Best Classical UTS)',D,'Classical ML','Model pemenang UTS; CCP + Optuna'),
 row('Random Forest — Ensemble','Random Forest (Ensemble)',base['Random Forest (Ensemble)'],'Ensemble','300 pohon; overfit pada 135 baris'),
 row('Gradient Boosting — Ensemble','Gradient Boosting (Ensemble)',base['Gradient Boosting (Ensemble)'],'Ensemble','Boosting; AUC terendah'),
 row('Histogram Gradient Boosting — Ensemble','Histogram Gradient Boosting (Ensemble)',base['Histogram Gradient Boosting (Ensemble)'],'Ensemble','AUC terbaik, F1 di bawah DT tuned'),
 row('MLP Baseline — Deep Learning T10','MLP Baseline (Deep Learning T10)',M['mlp_baseline'],'Deep Learning','Tanpa BN/Dropout; overfit'),
 row('MLP Regularized — Deep Learning T10','MLP Regularized (Deep Learning T10)',M['mlp_reguler'],'Deep Learning','BN + Dropout + AdamW + early stop'),
]
json.dump(rows, open(B/'hasil/final_tabel.json','w'), indent=2, ensure_ascii=False)

labels=[r['model'].split(' — ')[0].replace('Histogram Gradient Boosting','HGB').replace('Gradient Boosting','GB').replace('Random Forest','RF').replace('Logistic Regression','LogReg').replace('Decision Tree tuned','DT tuned').replace('Decision Tree default','DT default') for r in rows]
f1=[r['macro_f1'] for r in rows]; auc=[r['roc_auc'] for r in rows]; pr=[r['pr_auc'] for r in rows]
x=np.arange(len(rows)); w=0.27
fig,ax=plt.subplots(1,2,figsize=(10.2,3.6),gridspec_kw={'width_ratios':[2,1]})
ax[0].bar(x-w,f1,w,label='Macro F1',color='#245a81')
ax[0].bar(x,auc,w,label='ROC-AUC',color='#bd493f')
ax[0].bar(x+w,pr,w,label='PR-AUC',color='#2f7d5c')
ax[0].set_xticks(x); ax[0].set_xticklabels(labels,rotation=35,ha='right',fontsize=7)
ax[0].set_ylim(0,0.75); ax[0].legend(fontsize=7,frameon=False,ncol=3)
ax[0].set_title('(a) Metrik test 34 berkas',fontsize=9,fontweight='bold')
ax[0].grid(axis='y',alpha=.18); ax[0].spines[['top','right']].set_visible(False)
ms=[r['latency_ms'] for r in rows]
ax[1].barh(labels[::-1],ms[::-1],color='#c47a24')
ax[1].set_xscale('log'); ax[1].set_xlabel('ms per prediksi (log)')
ax[1].set_title('(b) Waktu inferensi model',fontsize=9,fontweight='bold')
ax[1].tick_params(labelsize=7); ax[1].grid(axis='x',alpha=.18)
ax[1].spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig(B/'gambar/perbandingan_final.png',dpi=300,bbox_inches='tight',facecolor='white')
print('ok')
