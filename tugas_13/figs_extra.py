#!/usr/bin/env python3
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, shap
from PIL import Image, ImageDraw, ImageFont
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier
BASE=Path(__file__).resolve().parent; P=BASE.parent
sys.path.insert(0,str(P/'eksperimen_tugas_06'))
from fitur_notaris import CAT,NUM,FiturNotaris
G=BASE/'gambar'
def rap(n):
    n=n.split('__',1)[-1]
    return n.replace('kategori_akta_','Akta: ').replace('hari_masuk_','Hari: ').replace('_',' ')
raw=pd.read_csv(P/'data/berkas_notaris_terisi (2).csv')
m=pd.to_datetime(raw.tgl_masuk); s=pd.to_datetime(raw.tgl_selesai)
raw['durasi_hari']=(s-m).dt.days; raw['terlambat']=(raw.durasi_hari>raw.sla_hari).astype(int)
y=raw.terlambat.to_numpy(); X=raw.drop(columns=['terlambat'])
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
fit=FiturNotaris().fit(Xtr)
prep=ColumnTransformer([('num',Pipeline([('i',SimpleImputer(strategy='median')),('s',StandardScaler())]),NUM),
 ('cat',Pipeline([('i',SimpleImputer(strategy='most_frequent')),('o',OneHotEncoder(handle_unknown='ignore',sparse_output=False))]),CAT)])
model=DecisionTreeClassifier(criterion='gini',max_depth=6,min_samples_leaf=3,min_samples_split=16,ccp_alpha=0.0035355,max_features='log2',random_state=42)
pipe=Pipeline([('f',fit),('p',prep),('m',model)]).fit(Xtr,ytr)
Atr=prep.transform(fit.transform(Xtr)); Ate=prep.transform(fit.transform(Xte))
names=[rap(n) for n in prep.get_feature_names_out()]
sv=shap.TreeExplainer(model)(Ate)
if sv.values.ndim==3:
    bv=np.asarray(sv.base_values); bv=bv[:,1] if bv.ndim==2 else bv
    sv=shap.Explanation(values=sv.values[:,:,1],base_values=bv,data=sv.data,feature_names=names)
plt.figure(figsize=(4.4,4.2))
shap.summary_plot(np.asarray(sv.values),Ate,feature_names=names,max_display=8,show=False)
plt.title('SHAP beeswarm (8 fitur teratas)',fontsize=8,fontweight='bold')
plt.tight_layout(); plt.savefig(G/'fig5_beeswarm.png',dpi=300,bbox_inches='tight',facecolor='white'); plt.close('all')
# case stacked FN1 and FP1
from lime.lime_tabular import LimeTabularExplainer
lime=LimeTabularExplainer(Atr,feature_names=names,class_names=['Tepat','Terlambat'],mode='classification',random_state=42,discretize_continuous=True)
for lab,bid in [('FN1','BRK_0001'),('FP1','BRK_0145')]:
    idx=int(np.where(Xte.id_berkas.to_numpy()==bid)[0][0])
    plt.figure(figsize=(4.4,3.4)); shap.plots.waterfall(sv[idx],max_display=6,show=False)
    plt.title(f'SHAP waterfall - {bid}',fontsize=8,fontweight='bold'); plt.tight_layout()
    wf=G/f'tmp_wf_{lab}.png'; plt.savefig(wf,dpi=300,bbox_inches='tight',facecolor='white'); plt.close('all')
    exp=lime.explain_instance(Ate[idx],model.predict_proba,num_features=6,num_samples=3000)
    fig=exp.as_pyplot_figure(); fig.set_size_inches(4.4,3.4); fig.suptitle(f'LIME - {bid}',fontsize=8,fontweight='bold'); fig.tight_layout()
    lf=G/f'tmp_lime_{lab}.png'; fig.savefig(lf,dpi=300,bbox_inches='tight',facecolor='white'); plt.close('all')
    a=Image.open(wf).convert('RGB'); b=Image.open(lf).convert('RGB')
    w=max(a.width,b.width); h=a.height+b.height+50
    c=Image.new('RGB',(w,h),'white'); c.paste(a,((w-a.width)//2,25)); c.paste(b,((w-b.width)//2,a.height+40))
    d=ImageDraw.Draw(c)
    try: f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',22)
    except Exception: f=ImageFont.load_default()
    d.text((8,2),'(A) SHAP Waterfall',fill='#1f2933',font=f)
    d.text((8,a.height+17),'(B) LIME',fill='#1f2933',font=f)
    c.save(G/f'fig6_case_{lab}.png')
print('ok')
