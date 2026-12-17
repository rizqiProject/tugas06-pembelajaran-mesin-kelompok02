#!/usr/bin/env python3
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, torch
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
BASE=Path(__file__).resolve().parent; P=BASE.parent; G=BASE/'gambar'
sys.path.insert(0,str(P/'eksperimen_tugas_06')); sys.path.insert(0,str(P/'tugas_10'))
from fitur_notaris import CAT,NUM,FiturNotaris
import eksperimen_mlp as T10
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'figure.dpi':300})
raw=pd.read_csv(P/'data/berkas_notaris_terisi (2).csv')
m=pd.to_datetime(raw.tgl_masuk); s=pd.to_datetime(raw.tgl_selesai)
raw['durasi_hari']=(s-m).dt.days; raw['terlambat']=(raw.durasi_hari>raw.sla_hari).astype(int)
y=raw.terlambat.to_numpy(); X=raw.drop(columns=['terlambat'])
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
fit=FiturNotaris().fit(Xtr)
prep=ColumnTransformer([('num',Pipeline([('i',SimpleImputer(strategy='median')),('s',StandardScaler())]),NUM),
 ('cat',Pipeline([('i',SimpleImputer(strategy='most_frequent')),('o',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),CAT)])
dt=DecisionTreeClassifier(criterion='gini',max_depth=6,min_samples_leaf=3,min_samples_split=16,ccp_alpha=0.0035355,max_features='log2',random_state=42)
p_dt=Pipeline([('f',fit),('p',prep),('m',dt)]).fit(Xtr,ytr).predict_proba(Xte)[:,1]
hgb=Pipeline([('f',fit),('p',prep),('m',HistGradientBoostingClassifier(random_state=42))]).fit(Xtr,ytr).predict_proba(Xte)[:,1]
data=T10.siapkan_fitur()
mlp=T10.MLPRegularized(data['n_fitur']); mlp.load_state_dict(torch.load(P/'tugas_10/hasil/model_reguler.pt',map_location='cpu')); mlp.eval()
f2=FiturNotaris().fit(data['X_tr']); pr2=ColumnTransformer([('num',Pipeline([('i',SimpleImputer(strategy='median')),('s',StandardScaler())]),NUM),('cat',Pipeline([('i',SimpleImputer(strategy='most_frequent')),('o',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),CAT)]).fit(f2.transform(data['X_tr']))
A=pr2.transform(f2.transform(data['X_test'])).astype('float32')
with torch.no_grad(): p_mlp=torch.sigmoid(mlp(torch.tensor(A))).numpy().ravel()
yte2=data['y_test']
# ---------- dashboard: bars + cost curve + radar
F=json.load(open(P/'tugas_12/hasil/final_tabel.json'))
short=['LogReg','DT def','DT tuned','RF','GB','HGB','MLP base','MLP reg']
fig=plt.figure(figsize=(7.6,6.0))
gs=fig.add_gridspec(2,2,height_ratios=[1.1,1])
ax=fig.add_subplot(gs[0,:])
x=np.arange(len(F)); w=0.27
ax.bar(x-w,[r['macro_f1'] for r in F],w,label='Macro F1',color='#245a81')
ax.bar(x,[r['roc_auc'] for r in F],w,label='ROC-AUC',color='#bd493f')
ax.bar(x+w,[r['pr_auc'] for r in F],w,label='PR-AUC',color='#2f7d5c')
ax.set_xticks(x); ax.set_xticklabels(short,rotation=35,ha='right',fontsize=6.5)
ax.set_ylim(0,0.62); ax.legend(fontsize=6,frameon=False,ncol=3); ax.tick_params(labelsize=7)
ax.set_title('(a) Metrik test 34 berkas',fontsize=8.5,fontweight='bold'); ax.grid(axis='y',alpha=.18); ax.spines[['top','right']].set_visible(False)
# cost curve
ax2=fig.add_subplot(gs[1,0])
ths=np.round(np.arange(0.02,0.99,0.01),2)
for nama,p,color in [('DT tuned',p_dt,'#245a81'),('MLP Reg',p_mlp,'#2f7d5c'),('HGB',hgb,'#c47a24')]:
    cost=[]
    for t in ths:
        pred=(p>=t).astype(int); tn,fp,fn,tp=confusion_matrix(yte2 if len(p)==len(yte2) else yte,pred,labels=[0,1]).ravel()
        cost.append(10*fn+fp)
    ax2.plot(ths,cost,color=color,lw=1.5,label=nama)
ax2.axvline(0.05,color='#bd493f',ls=':',lw=1,label='Ambang 0,05')
ax2.set_xlabel('Ambang keputusan'); ax2.set_ylabel('Biaya (FN:FP = 10:1)')
ax2.set_title('(b) Kurva biaya kesalahan',fontsize=8.5,fontweight='bold')
ax2.legend(fontsize=6,frameon=False); ax2.grid(alpha=.18); ax2.spines[['top','right']].set_visible(False)
# radar
ax3=fig.add_subplot(gs[1,1],polar=True)
cats=['F1','ROC','PR','Recall']; N=len(cats); ang=np.linspace(0,2*np.pi,N,endpoint=False).tolist(); ang+=ang[:1]
for nama,vals,color in [('DT tuned',[0.378,0.413,0.190,0.714],'#245a81'),('HGB',[0.433,0.529,0.233,0.0],'#c47a24'),('MLP Reg',[0.339,0.426,0.245,0.657],'#2f7d5c')]:
    v=vals+vals[:1]; ax3.plot(ang,v,color=color,lw=1.3,label=nama); ax3.fill(ang,v,color=color,alpha=.08)
ax3.set_xticks(ang[:-1]); ax3.set_xticklabels(cats,fontsize=6.5); ax3.tick_params(labelsize=6)
ax3.set_ylim(0,0.8); ax3.set_title('(c) Profil model',fontsize=8.5,fontweight='bold',pad=12)
ax3.legend(fontsize=5.5,frameon=False,loc='lower right',bbox_to_anchor=(1.25,-0.12))
fig.tight_layout(); fig.savefig(G/'fig2_dashboard.png',dpi=300,bbox_inches='tight',facecolor='white'); plt.close(fig)
# ---------- calibration
fig,ax=plt.subplots(figsize=(4.2,3.4))
for nama,p,color in [('DT tuned',p_dt,'#245a81'),('MLP Reg',p_mlp,'#2f7d5c'),('HGB',hgb,'#c47a24')]:
    yy=yte2 if len(p)==len(yte2) else yte
    prob,true=calibration_curve(yy,p,n_bins=4,strategy='quantile')
    ax.plot(prob,true,'o-',color=color,lw=1.4,ms=4,label=nama)
ax.plot([0,1],[0,1],'k--',lw=1,label='Kalibrasi sempurna')
ax.set_xlabel('Probabilitas prediksi'); ax.set_ylabel('Proporsi positif')
ax.set_title('Kurva kalibrasi (4 bin kuantil)',fontsize=8.5,fontweight='bold')
ax.legend(fontsize=6,frameon=False); ax.grid(alpha=.18); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig(G/'fig_calibration.png',bbox_inches='tight',facecolor='white'); plt.close(fig)
# ---------- forest bootstrap
B=json.load(open(P/'eksperimen_tugas_06/hasil/data/bootstrap_interval_tuned.json'))
keys=[('f1','Macro F1'),('recall','Recall'),('precision','Precision'),('f2','F2'),('average_precision','PR-AUC'),('roc_auc','ROC-AUC')]
fig,ax=plt.subplots(figsize=(4.2,3.0))
for i,(k,lab) in enumerate(keys):
    lo,hi,mean=B[k]['low'],B[k]['high'],B[k]['mean']
    ax.plot([lo,hi],[i,i],color='#245a81',lw=1.8); ax.plot(mean,i,'o',color='#bd493f',ms=4)
    ax.text(hi+0.02,i,f'{mean:.2f}'.replace('.',','),va='center',fontsize=6.5)
ax.set_yticks(range(len(keys))); ax.set_yticklabels([l for _,l in keys],fontsize=7)
ax.set_xlim(0,1.05); ax.set_xlabel('Nilai (titik = rata-rata bootstrap, garis = 95% CI)')
ax.set_title('Ketidakpastian metrik pada 34 berkas uji',fontsize=8.5,fontweight='bold')
ax.grid(axis='x',alpha=.18); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig(G/'fig_forest.png',bbox_inches='tight',facecolor='white'); plt.close(fig)
print('ok')
