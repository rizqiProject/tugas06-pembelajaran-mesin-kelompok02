import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import confusion_matrix, roc_curve, precision_recall_curve, roc_auc_score, average_precision_score
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'figure.dpi':300})
d=pd.read_csv('../eksperimen_tugas_06/hasil/data/prediksi_test_34.csv')
y=d.aktual.to_numpy(); p=d.p_tuned.to_numpy(); pred=(p>=0.05).astype(int)
cm=confusion_matrix(y,pred,labels=[0,1])
fig,ax=plt.subplots(figsize=(4.2,3.6))
im=ax.imshow(cm,cmap='Blues')
for i in range(2):
    for j in range(2):
        ax.text(j,i,str(cm[i,j]),ha='center',va='center',fontsize=14,color='white' if cm[i,j]>cm.max()/2 else '#1f2933')
ax.set_xticks([0,1]); ax.set_xticklabels(['Tepat waktu','Terlambat'])
ax.set_yticks([0,1]); ax.set_yticklabels(['Tepat waktu','Terlambat'])
ax.set_xlabel('Prediksi'); ax.set_ylabel('Aktual'); ax.set_title('Confusion matrix — ambang 0,05',fontsize=9,fontweight='bold')
fig.colorbar(im,ax=ax,fraction=0.046,pad=0.04)
fig.tight_layout(); fig.savefig('gambar/fig_cm.png',dpi=300,bbox_inches='tight',facecolor='white'); plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(7.6,3.2))
fpr,tpr,_=roc_curve(y,p); ax[0].plot(fpr,tpr,color='#245a81',lw=1.6,label=f'AUC {roc_auc_score(y,p):.3f}'.replace('.',','))
ax[0].plot([0,1],[0,1],'--',color='#697684',lw=1,label='Acak'); ax[0].set_xlabel('False Positive Rate'); ax[0].set_ylabel('True Positive Rate'); ax[0].set_title('(a) Kurva ROC',fontsize=9,fontweight='bold'); ax[0].legend(fontsize=7,frameon=False); ax[0].grid(alpha=.18)
pr,rc,_=precision_recall_curve(y,p); ax[1].plot(rc,pr,color='#bd493f',lw=1.6,label=f'AP {average_precision_score(y,p):.3f}'.replace('.',','))
ax[1].axhline(y.mean(),ls='--',color='#697684',lw=1,label='Prevalensi 0,206'); ax[1].set_xlabel('Recall'); ax[1].set_ylabel('Precision'); ax[1].set_title('(b) Kurva precision-recall',fontsize=9,fontweight='bold'); ax[1].legend(fontsize=7,frameon=False); ax[1].grid(alpha=.18)
for a in ax: a.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('gambar/fig_roc_pr.png',dpi=300,bbox_inches='tight',facecolor='white')
print('ok')
