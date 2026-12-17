#!/usr/bin/env python3
"""Full Paper Tugas 13 Kelompok 02 — format OJS JUTEI (dua kolom)."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
OUT = BASE / 'Tugas_13_FullPaper_ML_Kelompok_02_NOTARIS_PPAT.docx'
G = BASE / 'gambar'
F = json.loads((PROYEK / 'tugas_12' / 'hasil' / 'final_tabel.json').read_text())
E = json.loads((PROYEK / 'tugas_12' / 'hasil' / 'error5.json').read_text())
TNR = 'Times New Roman'

DOC = Document()
sec = DOC.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.9)
sec.bottom_margin = Cm(1.9)
sec.left_margin = Cm(2.0)
sec.right_margin = Cm(1.43)
sec.header_distance = Cm(0.8)
sec.footer_distance = Cm(0.8)


def P(text='', size=11, bold=False, italic=False,
      align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0.63, before=0, after=0,
      line=1.1, font=TNR, keep=False):
    p = DOC.add_paragraph()
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent) if indent else None
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if keep:
        pf.keep_with_next = True
    return p


def RICH(parts, size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0,
         before=0, after=0, line=1.0):
    p = DOC.add_paragraph()
    for text, bold, italic in parts:
        r = p.add_run(text)
        r.font.name = TNR
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(indent) if indent else None
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    return p


def H(text):
    return P(text, size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             indent=0, before=8, after=3, keep=True)


def SUB(text):
    return P(text, size=11, bold=True, italic=True,
             align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, before=5, after=2,
             keep=True)


def IMG(path, caption, cm=8.0):
    p = DOC.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(cm))
    c = P(caption, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
          before=0, after=7)
    c.paragraph_format.keep_together = True
    return p


def TABLE(data, lebar, caption, font=6.8, tengah=()):
    c = P(caption, size=8, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER,
          indent=0, before=5, after=2, keep=True)
    t = DOC.add_table(rows=len(data), cols=len(data[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, baris in enumerate(data):
        for j, nilai in enumerate(baris):
            sel = t.cell(i, j)
            sel.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = sel.paragraphs[0]
            r = p.add_run(str(nilai))
            r.font.name = TNR
            r.font.size = Pt(font)
            r.bold = (i == 0)
            p.paragraph_format.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or j in tengah)
                else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if i == 0:
                tcPr = sel._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:val'), 'clear')
                shd.set(qn('w:fill'), 'E8E8E8')
                tcPr.append(shd)
            sel.width = Cm(lebar[j])
    for i, row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if i < len(t.rows) - 1:
            for sel in row.cells:
                for par in sel.paragraphs:
                    par.paragraph_format.keep_with_next = True
    P('', size=3, after=4)
    return t


def angka(x, n=3):
    return f'{x:.{n}f}'.replace('.', ',')


# ============================================================ HALAMAN DEPAN
P('Deteksi Dini Keterlambatan Penyelesaian Akta Menggunakan Decision Tree '
  'Terpangkas dengan Optimasi Optuna dan Audit Explainable AI: Studi Kasus '
  'Kantor Notaris & PPAT Aries Buwana', size=18, bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, before=0, after=6, line=1.05)
P('Early Detection of Deed Completion Delays Using a Pruned Decision Tree with '
  'Optuna Optimization and Explainable AI Audit: A Case Study of Notary & PPAT '
  'Office Aries Buwana', size=12, bold=True, italic=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8, line=1.05)

P('Muhammad Rizqi Saputra¹, Dian Nur Cahya¹, Dicky Handia¹, '
  'Dr. Irwansyah Saputra, M.Kom.²', size=10.5, bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('¹Program Studi Informatika, Fakultas Teknologi Informasi, Universitas Nusa '
  'Mandiri, Jakarta, Indonesia', size=9,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=1)
P('²Dosen Pengampu, Universitas Nusa Mandiri, Jakarta, Indonesia', size=9,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=1)
P('Korespondensi: muhammadrizqi868@gmail.com', size=9,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8)

RICH([('Abstract—', True, False),
      ('Administrative delays in notary and land-deed offices are usually '
       'handled reactively, although every deed carries a service-level '
       'agreement (SLA). This study develops a leakage-free pipeline on 169 '
       'deed records (33 late, 19.5%) from Kantor Notaris & PPAT Aries Buwana, '
       'Jakarta. Six classical models and two Multi-Layer Perceptron (MLP) '
       'variants were compared under an identical stratified split (135 '
       'training, 34 test) and five-fold cross-validation. A pruned Decision '
       'Tree was tuned with 30 Optuna TPE trials; decision thresholds were '
       'selected from out-of-fold predictions using F2 and locked before test '
       'evaluation. TreeSHAP and LIME explained global and local behaviour. '
       'The tuned tree achieved recall 0.714 and macro F1 0.378 at threshold '
       '0.05, whereas Histogram Gradient Boosting reached the highest '
       'ROC-AUC (0.529) but flagged no late deed at 0.50. Deep learning did '
       'not outperform classical models (macro F1 0.339). At a 10:1 '
       'false-negative-to-false-positive cost ratio, the tuned tree was the '
       'cheapest (39 versus 42.2 and 70). XAI revealed a systematic shortcut: '
       'workload features contributed 0% of total |SHAP|, while deed category, '
       'weekday, and month accounted for 100%; all five critical errors were '
       'driven by calendar and category signals rather than SLA. The '
       'contribution is a reproducible, cost-aware, and auditable case study '
       'showing that feature design, not model complexity, limits performance '
       'on small administrative tabular data.', False, False)],
     size=9, indent=0, after=3)
RICH([('Keywords—', True, False),
      ('notary deed; delay prediction; decision tree; Optuna; threshold '
       'tuning; explainable AI; SHAP; LIME', False, True)],
     size=9, indent=0, after=6)

RICH([('Intisari—', True, False),
      ('Keterlambatan administrasi di kantor notaris dan PPAT umumnya ditangani '
       'secara reaktif, padahal setiap akta memiliki tenggat layanan (SLA). '
       'Penelitian ini membangun pipeline bebas kebocoran pada 169 berkas akta '
       '(33 terlambat, 19,5%) dari Kantor Notaris & PPAT Aries Buwana, Jakarta. '
       'Enam model klasik dan dua varian Multi-Layer Perceptron (MLP) '
       'dibandingkan pada pembagian terstratifikasi yang identik (135 latih, '
       '34 uji) dengan validasi silang lima lipatan. Decision Tree terpangkas '
       'dioptimasi melalui 30 trial Optuna TPE; ambang keputusan dipilih dari '
       'prediksi out-of-fold menggunakan F2 lalu dikunci sebelum evaluasi uji. '
       'TreeSHAP dan LIME menjelaskan perilaku global dan lokal. Decision Tree '
       'tertuning mencapai recall 0,714 dan macro F1 0,378 pada ambang 0,05, '
       'sedangkan Histogram Gradient Boosting memperoleh ROC-AUC tertinggi '
       '(0,529) tetapi tidak menandai satu pun keterlambatan pada ambang 0,50. '
       'Deep learning tidak mengungguli model klasik (macro F1 0,339). Pada '
       'rasio biaya false negative terhadap false positive 10:1, Decision Tree '
       'tertuning paling murah (39 berbanding 42,2 dan 70). Audit XAI '
       'menemukan shortcut sistematis: fitur beban kerja menyumbang 0% total '
       '|SHAP|, sedangkan kategori akta, hari, dan bulan menyumbang 100%; '
       'kelima kesalahan kritis dipicu sinyal kalender dan kategori, bukan '
       'SLA. Kontribusi penelitian ini adalah studi kasus yang reproducible, '
       'sadar biaya, dan dapat diaudit yang menunjukkan bahwa desain fitur, '
       'bukan kompleksitas model, membatasi kinerja pada data tabular '
       'administratif berukuran kecil.', False, False)],
     size=9, indent=0, after=3)
RICH([('Kata Kunci—', True, False),
      ('akta notaris; prediksi keterlambatan; decision tree; Optuna; kalibrasi '
       'ambang; explainable AI; SHAP; LIME', False, True)],
     size=9, indent=0, after=6)

# ============================================================ DUA KOLOM
sec2 = DOC.add_section(WD_SECTION.CONTINUOUS)
sec2.page_width = Cm(21.0)
sec2.page_height = Cm(29.7)
sec2.top_margin = Cm(1.9)
sec2.bottom_margin = Cm(1.9)
sec2.left_margin = Cm(2.0)
sec2.right_margin = Cm(1.43)
cols = sec2._sectPr.xpath('./w:cols')[0]
cols.set(qn('w:num'), '2')
cols.set(qn('w:space'), '289')

# ------------------------------------------------------------ I
H('I. PENDAHULUAN')
P('Kantor Notaris dan Pejabat Pembuat Akta Tanah (PPAT) menghasilkan akta '
  'otentik yang menjadi dasar peralihan hak, pendirian badan usaha, dan '
  'perbuatan hukum lain. Setiap berkas memiliki tenggat layanan yang berbeda '
  'menurut jenis dan kompleksitas aktanya, sementara prioritas kerja harian '
  'masih ditentukan oleh pengalaman staf. Digitalisasi dokumen notaris di '
  'Indonesia telah dibahas dari sisi hukum [1], tetapi kajian yang mengukur '
  'risiko keterlambatan berkas secara kuantitatif masih sangat terbatas.')
P('Pada data kantor mitra, 33 dari 169 berkas (19,5%) melewati tenggat '
  'layanan. Ketidakseimbangan ini membuat akurasi menjadi ukuran yang '
  'menyesatkan: model yang selalu memprediksi tepat waktu memperoleh akurasi '
  '80,5% tetapi recall nol. Dampak keterlambatan bersifat asimetris karena '
  'satu berkas yang lolos dapat merugikan klien, bank, dan reputasi kantor, '
  'sedangkan satu alarm palsu hanya menambah pemeriksaan manual.')
P('Literatur prediksi keterlambatan banyak berasal dari domain pembayaran '
  'faktur dan kredit. Schoonbee dkk. [2] memprediksi keterlambatan pembayaran '
  'faktur dengan pembelajaran mesin, sedangkan Leevy dkk. [3] dan Mekhaldi '
  'dkk. [4] menyoroti optimasi ambang pada data tidak seimbang. Namun, '
  'domain administrasi notaris memiliki karakter berbeda: jumlah data kecil, '
  'fitur didominasi kategori akta dan kalender, serta label ditentukan aturan '
  'SLA yang eksplisit.')
P('Perdebatan tentang deep learning pada data tabular juga belum selesai. '
  'Shwartz-Ziv dan Armon [5] menunjukkan bahwa model pohon tetap unggul pada '
  'data tabular berukuran kecil, sejalan dengan survei Borisov dkk. [6] dan '
  'Somvanshi dkk. [7]. Temuan tersebut menuntut pembandingan empiris, bukan '
  'asumsi, pada setiap dataset baru.')
P('Dua celah lain adalah kalibrasi ambang dan audit interpretabilitas. '
  'Tinjauan cost-sensitive learning [8], [9] menegaskan bahwa ambang optimal '
  'bergantung pada biaya kesalahan. Di sisi lain, SHAP dan LIME telah dipakai '
  'pada kredit [10], kesehatan [11], dan deteksi intrusi [12], serta '
  'ditinjau secara metodologis [13], [14], tetapi jarang dipakai untuk '
  'mengaudit apakah model memakai fitur yang benar secara domain. Padahal '
  'XAI justru paling bernilai ketika mengungkap jalan pintas yang tidak '
  'terlihat dari metrik agregat.')
P('Dari sisi optimasi, Optuna TPE [15] telah diterapkan pada berbagai domain '
  '[16], [17] dan terbukti efisien untuk anggaran trial terbatas. Decision '
  'Tree dipilih karena interpretabilitasnya, sementara Random Forest [18] '
  'menjadi pembanding ensemble. Untuk interpretasi lokal, SHAP [19] memberi '
  'kontribusi aditif yang eksak pada model pohon, sedangkan LIME memberi '
  'surrogate linear pada sekitar sampel.')
P('Penelitian ini menjawab empat pertanyaan: (i) seberapa baik model klasik '
  'dan deep learning memisahkan berkas terlambat pada data 169 berkas; '
  '(ii) apakah optimasi Optuna dan kalibrasi ambang meningkatkan kegunaan '
  'operasional; (iii) fitur apa yang sebenarnya dipakai model menurut SHAP '
  'dan LIME; dan (iv) rekomendasi apa yang dapat diturunkan untuk mitra. '
  'Kontribusi utamanya adalah pipeline bebas kebocoran yang dapat '
  'direproduksi, komparasi delapan model dengan analisis biaya, serta audit '
  'XAI yang menemukan bahwa fitur beban kerja sama sekali tidak dipakai.')

P('Kantor notaris juga menghadapi tekanan regulasi dan ekspektasi klien '
  'terhadap kepastian waktu. Ketika satu berkas tertunda, dampaknya menjalar '
  'ke jadwal bank, akta turunan, dan kepastian hukum pihak yang bertransaksi. '
  'Karena itu, sistem peringatan dini yang dapat menjelaskan alasannya bukan '
  'sekadar alat bantu, melainkan bagian dari tata kelola layanan. Penelitian '
  'ini menempatkan transparansi sebagai syarat, bukan pelengkap: setiap '
  'prediksi harus dapat ditelusuri ke fitur yang tersedia sebelum berkas '
  'masuk.')
P('Kebaruan penelitian terletak pada kombinasi tiga hal yang jarang muncul '
  'bersama: data administrasi privat berukuran kecil, protokol evaluasi yang '
  'memisahkan pemilihan ambang dari pengujian, dan audit XAI yang diarahkan '
  'untuk mencari kesalahan desain fitur. Dengan kombinasi ini, penelitian '
  'tidak berhenti pada klaim "model A lebih baik dari model B", tetapi '
  'menjelaskan mengapa dan fitur mana yang harus diperbaiki. Repositori kode '
  'disiapkan agar hasil dapat direplikasi dan diaudit pihak ketiga.')

# ------------------------------------------------------------ II
H('II. METODE PENELITIAN')
SUB('A. Landasan Teori')
P('Decision Tree adalah model klasifikasi yang mempartisi ruang fitur secara '
  'rekursif. Setiap simpul memilih pemisahan yang memaksimalkan penurunan '
  'impurity Gini, G = 1 − Σ p_k², dengan p_k proporsi kelas pada simpul. '
  'Tanpa pembatasan, pohon tumbuh hingga menghafal data latih. Prapemangkasan '
  '(max_depth, min_samples_leaf, min_samples_split) dan pascapemangkasan '
  'cost-complexity (ccp_alpha) dipakai untuk mengendalikan kompleksitas. '
  'Random Forest [18] membangun banyak pohon pada sampel bootstrap dan '
  'merata-ratakan probabilitasnya untuk menurunkan varians, sedangkan '
  'Gradient Boosting menambahkan pohon secara berurutan untuk mengoreksi '
  'residual.')
P('Ketidakseimbangan kelas membuat akurasi tidak layak. Dua pendekatan yang '
  'banyak diteliti adalah cost-sensitive learning [8], [9] dan optimasi '
  'ambang keputusan [3], [4]. Pada pendekatan kedua, model menghasilkan '
  'probabilitas lalu ambang t dipilih untuk memaksimalkan fungsi utilitas '
  'seperti F2 atau biaya. Ambang optimal tidak harus 0,50 dan bergantung pada '
  'rasio biaya false negative terhadap false positive.')
P('Optimasi hiperparameter Bayesian dengan Tree-structured Parzen Estimator '
  '(TPE) pada Optuna [15] memodelkan dua distribusi kepadatan, l(x) untuk '
  'konfigurasi berperforma baik dan g(x) untuk yang buruk, lalu memilih '
  'kandidat berikutnya dengan memaksimalkan rasio l(x)/g(x). Pendekatan ini '
  'lebih efisien daripada grid atau random search ketika anggaran evaluasi '
  'terbatas, sebagaimana ditunjukkan pada berbagai domain [16], [17].')
P('SHAP [19] mengadopsi Shapley value dari teori permainan kooperatif. Untuk '
  'model f, kontribusi fitur memenuhi f(x) = E[f(X)] + Σ φ_i, sehingga '
  'prediksi dapat diuraikan secara aditif. TreeSHAP menghitung nilai ini '
  'secara eksak dan cepat untuk model pohon. LIME melatih model linear '
  'surrogate di sekitar satu sampel melalui perturbasi dan pembobotan '
  'kedekatan. Keduanya telah dipakai luas pada kredit [10], kesehatan [11], '
  'dan deteksi intrusi [12], serta ditinjau secara metodologis [13], [14]. '
  'Namun, XAI juga dapat berfungsi sebagai alat audit: bila satu fitur '
  'mendominasi di luar kewajaran atau fitur domain utama bernilai nol, '
  'temuan itu lebih penting daripada sekadar peringkat fitur.')

SUB('B. Dataset dan Label')
P('Dataset berasal dari rekapitulasi internal Kantor Notaris & PPAT Aries '
  'Buwana periode 18 April 2024 sampai 12 Oktober 2026 sebanyak 169 berkas '
  'dan 10 atribut mentah. Label ditetapkan deterministik: terlambat = 1 bila '
  'selisih tanggal selesai dan tanggal masuk lebih besar daripada sla_hari. '
  'Hasilnya 33 positif (19,5%) dan 136 negatif. Durasi penyelesaian '
  'berkisar 2–33 hari (rata-rata 10,54), sedangkan SLA 5–40 hari dengan '
  'median 14 hari. Tabel I merangkum atribut yang dipakai.')
TABLE([
    ['Fitur', 'Tipe', 'Rentang / Statistik', 'Makna'],
    ['kategori_akta', 'Kategorikal (14)', 'PKR_PT 66; AJB_Saham 24',
     'Jenis layanan akta'],
    ['jumlah_penghadap', 'Integer', '1–14; rata-rata 3,07',
     'Pihak yang harus hadir'],
    ['sla_hari', 'Integer', '5–40; median 14', 'Tenggat layanan'],
    ['antrean_berjalan', 'Integer (turunan)', '0–8; rata-rata 2,36',
     'Berkas terbuka saat masuk'],
    ['ada_rups', 'Biner (turunan)', '0/1', 'RUPS sudah berlangsung'],
    ['bulan_sin, bulan_cos', 'Float (turunan)', '−1 sampai 1',
     'Siklus musiman bulan'],
    ['hari_masuk', 'Kategorikal (5)', 'Senin–Jumat', 'Hari berkas diterima'],
    ['terlambat', 'Biner (label)', '33 positif (19,5%)', 'Target klasifikasi'],
], lebar=[2.0, 1.7, 2.2, 2.1], font=6.6,
   caption='TABEL I. ATRIBUT DATASET DAN RINGKASAN STATISTIK')

SUB('C. Pipeline Bebas Kebocoran Data')
P('Fitur dibentuk oleh transformer khusus. Antrean berjalan dihitung dari '
  'histori berkas yang tanggal masuknya lebih awal dan belum selesai pada '
  'saat berkas baru masuk; histori hanya diambil dari data latih tempat '
  'transformer di-fit. Bulan didekomposisi menjadi sinus dan kosinus agar '
  'Desember dan Januari berdekatan, hari masuk dijadikan kategori, dan '
  'indikator RUPS diturunkan dari tgl_rups. Setelah One-Hot Encoding, dimensi '
  'masukan menjadi 25 fitur. Seluruh imputer, encoder, dan StandardScaler '
  'di-fit hanya pada data latih; data validasi dan uji hanya ditransformasi. '
  'SMOTE tidak dipakai karena 21 contoh positif tidak cukup untuk '
  'menghasilkan sampel sintetis yang realistis; ketidakseimbangan ditangani '
  'dengan pos_weight 4,14 pada BCEWithLogitsLoss untuk MLP dan ambang untuk '
  'model klasik.')
TABLE([
    ['Tahap', 'Di-fit pada', 'Data uji', 'Status'],
    ['Imputer, scaler, one-hot', 'Train (108/135)', 'transform()', 'Bebas leakage'],
    ['Fitur antrean', 'Histori train', 'transform()', 'Bebas leakage'],
    ['Pemilihan ambang', 'OOF train / validasi', 'Tidak dipakai', 'Terkunci'],
    ['Early stopping MLP', 'Validation 27', 'Tidak dipakai', 'Terkunci'],
    ['SMOTE / augmentasi', 'Tidak dipakai', '—', 'Data asli utuh'],
], lebar=[2.4, 1.9, 1.5, 1.7], font=6.6, tengah=(1, 2, 3),
   caption='TABEL II. CHECKLIST PENCEGAHAN KEBOCORAN DATA')
P('Tabel II merangkum pemisahan tegas antara data yang boleh dipakai untuk '
  'melatih/memilih dan data yang hanya dievaluasi. Tidak ada satu pun '
  'statistik data uji yang merembes ke pelatihan, dan ambang dikunci sebelum '
  'evaluasi akhir. Protokol ini dapat diperiksa ulang melalui kode yang '
  'disertakan.')
P('Pembagian data mengikuti Proposal UTS: 135 berkas latih (26 positif) dan '
  '34 berkas uji (7 positif) dengan stratifikasi dan random_state 42. Data '
  'uji dikunci dan hanya dievaluasi sekali. Untuk MLP, data latih dipecah '
  'lagi menjadi 108 latih dan 27 validasi (stratified) guna early stopping '
  'dan pemilihan ambang. Gambar 1 merangkum alur penelitian.')
IMG(G / 'fig1_pipeline.png',
    'Gambar 1. Alur penelitian: dari data dan label hingga audit XAI.', 7.6)

SUB('D. Model dan Optimasi Hiperparameter')
P('Enam model klasik dilatih: Logistic Regression, Decision Tree default, '
  'Random Forest (300 pohon) [18], Gradient Boosting, dan Histogram Gradient '
  'Boosting. Decision Tree terbaik dioptimasi dengan Optuna TPE [15] selama '
  '30 trial dan Stratified 5-Fold Cross Validation pada data latih; '
  'objective-nya macro F1. Ruang pencarian mencakup criterion, max_depth, '
  'min_samples_leaf, min_samples_split, ccp_alpha, class_weight, dan '
  'max_features. Trial terbaik (trial #13) memakai gini, max_depth 6, '
  'min_samples_leaf 3, min_samples_split 16, ccp_alpha 0,003536, '
  'max_features log2, dan class_weight None, dengan macro F1 CV 0,5532.')
P('Dua varian Multi-Layer Perceptron (MLP) diuji dengan PyTorch: baseline '
  '(25–32–16–1, tanpa BatchNorm dan Dropout, Adam, 80 epoch) dan regularized '
  '(25–64–32–1, BatchNorm1d, Dropout 0,4/0,3, AdamW weight decay 1e-3, early '
  'stopping patience 20). Keduanya memakai ReLU, Sigmoid keluaran, batch 8, '
  'dan pos_weight 4,14, diulang pada lima seed. Tabel III merangkum '
  'konfigurasi utama.')
TABLE([
    ['Model', 'Konfigurasi', 'Keterangan'],
    ['Logistic Regression', 'default; max_iter 2000', 'Baseline linier'],
    ['Decision Tree default', 'default', 'Baseline pohon'],
    ['Decision Tree tuned', 'gini; depth 6; leaf 3; split 16; '
     'ccp_alpha 0,003536; log2', 'Model usulan (Optuna #13)'],
    ['Random Forest', '300 pohon', 'Ensemble bagging'],
    ['Gradient Boosting', 'default', 'Ensemble boosting'],
    ['Histogram GB', 'default', 'Ensemble boosting cepat'],
    ['MLP Baseline', '25–32–16–1; Adam; 80 epoch', 'Deep learning T10'],
    ['MLP Regularized', '25–64–32–1; BN; Dropout 0,4/0,3; AdamW; '
     'early stop 20', 'Deep learning T10'],
], lebar=[2.2, 3.6, 2.2], font=6.6,
   caption='TABEL III. KONFIGURASI MODEL YANG DIBANDINGKAN')

SUB('E. Kalibrasi Ambang, Metrik, dan Analisis Biaya')
P('Ambang dipilih dari prediksi out-of-fold data latih dengan F2 maksimum, '
  'karena false negative lebih mahal daripada false positive. Prosedur ini '
  'menghasilkan ambang 0,05 untuk Decision Tree tuned dan guardrail 0,19; '
  'data uji tidak dipakai memilih ambang. Metrik yang dilaporkan adalah '
  'macro F1, ROC-AUC, PR-AUC, recall kelas terlambat, dan waktu inferensi '
  'per berkas (median 300 prediksi pada CPU yang sama). Biaya kesalahan '
  'dihitung sebagai C = FN × r + FP untuk rasio r = 5, 10, dan 20, dengan '
  'asumsi eksplisit bahwa satu false negative bernilai r kali satu false '
  'positive. Analisis sensitivitas ini menunjukkan apakah kesimpulan '
  'bergantung pada satu asumsi biaya.')

SUB('F. Explainable AI: SHAP dan LIME')
P('TreeSHAP [19] dipakai untuk menjelaskan model pohon pada 34 berkas uji, '
  'baik secara global (mean |SHAP| dan beeswarm) maupun lokal (waterfall). '
  'Karena model bekerja pada fitur hasil encoding, nilai SHAP dijumlahkan '
  'per kolom lalu diagregasi per kelompok fitur: kategori akta, hari masuk, '
  'siklus bulan, dan beban kerja. LIME dijalankan pada indeks yang sama '
  'dengan 3.000 sampel perturbasi dan random_state 42; stabilitasnya diuji '
  'pada tiga seed (42, 7, 2024). Lima kasus lokal dipilih: satu true '
  'positive, dua false negative, dan dua false positive dari kategori '
  'berbeda. Kesepakatan top-5 SHAP dan LIME diukur dengan Jaccard.')

# ------------------------------------------------------------ III
H('III. HASIL DAN PEMBAHASAN')
SUB('A. Komparasi Lintas Model')
P('Tabel IV menyajikan delapan model pada 34 berkas uji yang sama. Tidak ada '
  'model yang melewati ROC-AUC 0,53, sehingga masalah utama bukan pada '
  'algoritma melainkan pada kualitas fitur. Histogram Gradient Boosting (HGB) '
  'memperoleh ROC-AUC tertinggi (0,529) dan PR-AUC 0,233, tetapi pada ambang '
  '0,50 recall-nya nol; macro F1 0,433 hanya berasal dari kelas mayoritas. '
  'Decision Tree default justru memiliki macro F1 tertinggi (0,444) pada '
  'ambang 0,50, tetapi hanya menemukan satu dari tujuh keterlambatan. '
  'Decision Tree tuned sengaja menurunkan ambang ke 0,05 sehingga F1 turun '
  'menjadi 0,378 dan recall naik ke 0,714. Pertukaran ini disengaja: satu '
  'berkas terlambat yang lolos lebih mahal daripada beberapa pemeriksaan '
  'tambahan.')
baris = [['Model', 'Ambang', 'F1', 'ROC', 'PR', 'ms']]
for r in F:
    nama = (r['model'].replace(' — Baseline UTS', '')
            .replace(' — Best Classical UTS', '')
            .replace(' — Ensemble', '')
            .replace(' — Deep Learning T10', ''))
    baris.append([nama, '0,05' if 'tuned' in r['model'] else
                  ('0,39' if 'MLP' in r['model'] else '0,50'),
                  angka(r['macro_f1']), angka(r['roc_auc']),
                  angka(r['pr_auc']), angka(r['latency_ms'], 2)])
TABLE(baris, lebar=[2.9, 1.1, 1.1, 1.1, 1.1, 0.9], font=6.4,
      tengah=(1, 2, 3, 4, 5),
      caption='TABEL IV. KOMPARASI FINAL DELAPAN MODEL PADA 34 BERKAS UJI')
P('Deep learning tidak unggul. MLP Regularized memperoleh macro F1 0,339, '
  'ROC-AUC 0,426, dan PR-AUC 0,245; PR-AUC-nya lebih tinggi daripada Decision '
  'Tree tuned (0,190), tetapi F1 dan recall lebih rendah dan variasi '
  'antar-seed besar (F1 0,17–0,62). Temuan ini sejalan dengan Shwartz-Ziv dan '
  'Armon [5] serta survei [6], [7] bahwa pada data tabular kecil model pohon '
  'lebih efisien secara sampel. Dari sisi waktu, Decision Tree hanya '
  '0,20–0,31 ms per berkas, MLP 0,10–0,19 ms, HGB 1,94 ms, dan Random Forest '
  '34,06 ms karena mengevaluasi 300 pohon. End-to-end, pembentukan fitur '
  'antrean menambah 15–24 ms untuk semua model sehingga perbedaan algoritma '
  'nyaris tidak terasa pada layanan web. Gambar 2 merangkum metrik tersebut.')
_m = json.loads((PROYEK / 'tugas_10' / 'hasil' / 'metrik.json').read_text())
baris = [['Seed', 'F1', 'Recall', 'ROC', 'PR']]
for x in _m['per_seed_reguler']:
    baris.append([str(x['seed']), angka(x['macro_f1']), angka(x['recall']),
                  angka(x['roc_auc']), angka(x['pr_auc'])])
TABLE(baris, lebar=[1.0, 1.2, 1.2, 1.2, 1.2], font=6.6,
      tengah=(0, 1, 2, 3, 4),
      caption='TABEL V. VARIASI HASIL MLP REGULARIZED PADA LIMA SEED')
P('Tabel V memperlihatkan variasi antar-seed yang besar: macro F1 berkisar '
  '0,17 sampai 0,62 dan ROC-AUC 0,27 sampai 0,66. Rentang ini menunjukkan '
  'satu kali pelatihan tidak cukup untuk menyimpulkan performa MLP pada 21 '
  'contoh positif. Sebaliknya, Decision Tree deterministik pada seed yang '
  'sama sehingga lebih mudah diaudit dan direplikasi.')
IMG(G / 'fig2_dashboard.png',
    'Gambar 2. Dashboard komparasi: (a) metrik delapan model, (b) kurva biaya '
    'kesalahan pada rasio FN:FP 10:1, (c) profil empat model.', 8.0)

P('Tabel VI memperlihatkan sensitivitas ambang pada Decision Tree tuned. Pada '
  'ambang 0,50 tidak ada alarm sehingga recall nol. Penurunan ambang ke 0,19 '
  'menaikkan recall ke 0,571 dengan 23 alarm, dan ambang 0,05 memberi recall '
  '0,714 dengan 24 alarm. Pola ini konsisten dengan literatur bahwa ambang '
  'default bukan pilihan netral [3], [4].')
TABLE([
    ['Ambang', 'Precision', 'Recall', 'F1', 'FN', 'Alarm'],
    ['0,50 (default)', '0,000', '0,000', '0,000', '7', '3'],
    ['0,30', '0,182', '0,286', '0,222', '5', '11'],
    ['0,25', '0,143', '0,286', '0,190', '5', '14'],
    ['0,19 (guardrail)', '0,174', '0,571', '0,267', '3', '23'],
    ['0,05 (F2 OOF)', '0,208', '0,714', '0,323', '2', '24'],
], lebar=[1.7, 1.1, 1.0, 0.9, 0.7, 0.9], font=6.4,
   tengah=(1, 2, 3, 4, 5),
   caption='TABEL VI. SENSITIVITAS AMBANG DECISION TREE TUNED PADA DATA UJI')

P('Gambar 3 menunjukkan riwayat 30 trial Optuna. Perbaikan terbesar terjadi '
  'pada delapan trial pemanasan, lalu melandai setelah trial ke-15; trial '
  'terbaik (#13) mencapai macro F1 0,5532. Pola ini sesuai karakter TPE yang '
  'memusatkan pencarian setelah distribusi l(x) dan g(x) terbentuk [15]. '
  'Karena kurva mendatar sebelum trial ke-30, penambahan trial besar '
  'kemungkinan tidak memberi peningkatan berarti pada dataset ini.')
IMG(G / 'fig8_optuna.png',
    'Gambar 3. Riwayat 30 trial Optuna dan nilai terbaik sejauh ini.', 7.6)

P('Gambar 4 memperlihatkan kurva ambang pada prediksi out-of-fold data '
  'latih. Recall naik tajam ketika ambang diturunkan, sedangkan precision '
  'turun perlahan; puncak F2 berada di sekitar 0,05, lebih rendah daripada '
  'puncak F1 di sekitar 0,25. Perbedaan posisi puncak inilah yang membuat '
  'pilihan ambang bergantung pada fungsi biaya, bukan pada satu metrik '
  'tunggal.')
IMG(PROYEK / 'eksperimen_tugas_06' / 'hasil' / 'grafik' /
    '03_threshold_tuning_oof.png',
    'Gambar 4. Sensitivitas precision, recall, dan F2 terhadap ambang pada '
    'prediksi out-of-fold data latih.', 7.8)

SUB('C. Analisis Biaya Kesalahan')
P('Karena mitra tidak memakai F1 secara langsung, confusion matrix '
  'diterjemahkan menjadi biaya relatif. Pada rasio FN:FP = 10:1, Decision '
  'Tree tuned mencatat biaya 39 (2 × 10 + 19), MLP Regularized 42,2 '
  '(2,4 × 10 + 18,2), dan HGB 70 (7 × 10 + 0). Decision Tree tuned menang '
  'pada ketiga rasio (Tabel VII). HGB yang unggul pada ROC-AUC justru paling '
  'mahal karena ambang 0,50 tidak menandai satu pun keterlambatan. Hasil ini '
  'memperkuat literatur cost-sensitive [8], [9] bahwa pemilihan model harus '
  'memakai fungsi biaya mitra, bukan metrik agregat. Rasio biaya masih '
  'ilustratif; wawancara dengan staf diperlukan untuk menggantinya dengan '
  'estimasi jam kerja.')
TABLE([
    ['Model (ambang)', 'FN', 'FP', '5:1', '10:1', '20:1'],
    ['DT tuned (0,05)', '2', '19', '29', '39', '59'],
    ['MLP Regularized (0,39)', '2,4', '18,2', '30,2', '42,2', '66,2'],
    ['Histogram GB (0,50)', '7', '0', '35', '70', '140'],
], lebar=[3.2, 0.9, 0.9, 0.9, 0.9, 1.0], font=6.6,
   tengah=(1, 2, 3, 4, 5),
   caption='TABEL VII. BIAYA RELATIF KESALAHAN PADA TIGA RASIO FN:FP')

SUB('D. Perbandingan dengan SOTA')
P('Tabel VIII membandingkan hasil dengan tiga rujukan. Perbandingan dilakukan '
  'kontekstual karena dataset, label, dan skala berbeda. Lessmann dkk. '
  'melaporkan AUC 0,75–0,90 pada delapan dataset kredit [20], sedangkan '
  'penelitian ini memperoleh 0,41–0,53. Kesenjangan itu wajar: data hanya '
  '169 baris, 21 positif pada data latih, dan fitur beban kerja tidak '
  'terpakai. Sebaliknya, temuan tentang pentingnya PR-AUC pada kelas langka '
  '[3] dan ambang optimal yang bukan 0,50 [4] terkonfirmasi: recall naik '
  'dari 0 menjadi 0,714 ketika ambang digeser.')
TABLE([
    ['Studi', 'Dataset', 'Metrik', 'Gap terhadap penelitian ini'],
    ['Lessmann dkk. [20]', '8 dataset kredit', 'AUC 0,75–0,90',
     'Data besar dan fitur kaya; AUC kami 0,41–0,53'],
    ['Leevy dkk. [3]', 'Kredit, tidak seimbang', 'PR-AUC lebih informatif',
     'Kami melaporkan PR-AUC 0,18–0,25'],
    ['Mekhaldi dkk. [4]', 'Kesehatan, ambang', 'Ambang optimal ≠ 0,50',
     'F2 OOF 0,05 menaikkan recall ke 0,714'],
], lebar=[1.7, 1.8, 1.7, 2.8], font=6.4,
   caption='TABEL VIII. PERBANDINGAN KONTEKSTUAL DENGAN SOTA')

SUB('E. Interpretasi Global SHAP')
P('Gambar 5 menunjukkan delapan fitur dengan mean |SHAP| terbesar. Seluruhnya '
  'berasal dari kategori akta, hari masuk, dan siklus bulan; fitur sla_hari, '
  'antrean_berjalan, jumlah_penghadap, dan ada_rups bernilai nol karena tidak '
  'pernah dipilih sebagai titik pemisah. Hari Kamis menurunkan risiko '
  '(mean |SHAP| 0,0421), sedangkan PPJB (0,0410), PKR PT (0,0315), dan '
  'komponen bulan menaikkan risiko. Agregasi kelompok pada Gambar 6 '
  'menegaskan ketimpangan: kategori akta 36,5%, hari masuk 35,6%, siklus '
  'bulan 27,9%, dan beban kerja 0%. Kontribusi fitur terbesar hanya 17,6%, '
  'jauh di bawah ambang bahaya 80%, sehingga tidak ada indikasi kebocoran '
  'data melalui satu fitur.')
IMG(G / 'fig3_mean_shap.png',
    'Gambar 5. Delapan fitur dengan mean |SHAP| terbesar.', 7.6)
IMG(G / 'fig4_grup.png',
    'Gambar 6. Agregasi mean |SHAP| per kelompok fitur.', 7.6)
IMG(G / 'fig5_beeswarm.png',
    'Gambar 7. Beeswarm SHAP delapan fitur teratas pada 34 berkas uji.', 7.6)
_x = json.loads((PROYEK / 'tugas_11' / 'hasil' / 'xai.json').read_text())
_g = _x['grup']
_total = sum(_g.values())
baris = [['Kelompok fitur', 'Total |SHAP|', 'Porsi']]
for k, v in _g.items():
    baris.append([k, angka(v, 4), f'{v / _total * 100:.1f}%'.replace('.', ',')])
TABLE(baris, lebar=[2.8, 1.8, 1.4], font=6.6, tengah=(1, 2),
      caption='TABEL IX. KONTRIBUSI KELOMPOK FITUR TERHADAP PREDIKSI')
P('Tabel IX menegaskan bahwa fitur beban kerja tidak memberi kontribusi sama '
  'sekali. Model hanya bergantung pada kategori akta, hari masuk, dan siklus '
  'bulan. Secara metodologis, ini bukan pelanggaran leakage karena ketiganya '
  'tersedia saat berkas masuk; namun secara domain, model belum menangkap '
  'penyebab utama keterlambatan.')
P('Temuan ini adalah inti kontribusi kritis penelitian. Model mempelajari '
  '"kapan berkas masuk" dan "akta jenis apa", bukan "seberapa berat '
  'pekerjaannya". Ini shortcut kalender: jalan pintas yang berkorelasi dengan '
  'label pada data latih tetapi tidak menjelaskan sebab keterlambatan. '
  'Tanpa audit XAI, metrik agregat akan menyembunyikan cacat desain fitur '
  'ini. Sebaliknya, pemakaian fitur kategori dan kalender bukan pelanggaran '
  'leakage karena keduanya tersedia saat berkas masuk; yang salah adalah '
  'ketergantungan tunggal pada fitur tersebut.')

SUB('F. Analisis Error Lokal')
P('Lima kasus kritis diringkas pada Tabel X. Kasus TP BRK_0167 (Keputusan '
  'Yayasan, SLA 21, durasi 29, p = 0,312) benar ditandai, tetapi pendorongnya '
  'bulan_cos (+0,072) dan bukan Hari Senin (+0,044), bukan keterlambatan 8 '
  'hari di atas SLA. FN1 BRK_0001 (Kuasa, SLA 5, durasi 10, p = 0,045) '
  'terlambat 5 hari tetapi skornya tepat di bawah ambang; SHAP menunjuk bukan '
  'PKR PT (−0,079) dan bulan_cos rendah (−0,072). FN2 BRK_0075 (PKR PT, '
  'SLA 14, durasi 18, p = 0,000) gagal total karena Hari Kamis (−0,112) dan '
  'bulan_sin (−0,057). FP1 BRK_0145 (PPJB, SLA 10, durasi 8, p = 0,600) '
  'dipicu PPJB +0,298, dan FP2 BRK_0017 (PKR PT, SLA 14, durasi 14, '
  'p = 0,400) dipicu Hari Jumat (+0,096) dan PKR PT (+0,094).')
baris = [['Kasus', 'Profil', 'Pemicu XAI', 'Akar masalah']]
for i, item in enumerate(E, 1):
    top = '; '.join(f'{n} {v:+.2f}'.replace('.', ',')
                    for n, v in item['shap_top3'][:2])
    baris.append([item['label'] + ' ' + item['id'],
                  f"{item['kategori']}; SLA {item['sla']}; durasi {item['durasi']}",
                  top, 'Kalender/kategori, bukan SLA'])
TABLE(baris, lebar=[1.6, 2.5, 2.5, 1.4], font=6.2,
      caption='TABEL X. LIMA KASUS ERROR KRITIS DAN PEMICU XAI')
IMG(G / 'fig6_case_FN1.png',
    'Gambar 8. Kasus FN BRK_0001: (A) SHAP Waterfall dan (B) LIME.', 7.6)
IMG(G / 'fig6_case_FP1.png',
    'Gambar 9. Kasus FP BRK_0145: (A) SHAP Waterfall dan (B) LIME.', 7.6)
P('Pola yang muncul sistematis: kelima kasus, baik benar maupun salah, '
  'dijelaskan kalender dan kategori; tidak satu pun oleh SLA atau antrean. '
  'LIME memberi kesimpulan serupa; kesepakatan top-5 SHAP dan LIME rata-rata '
  '0,518 (Jaccard), dan LIME stabil pada tiga seed (4/5, 4/5, 5/5 fitur '
  'bertahan). Perbedaan lokal antara SHAP dan LIME wajar karena SHAP eksak '
  'terhadap baseline, sedangkan LIME melatih surrogate linear pada perturbasi '
  'acak.')

P('Tabel XI memperlihatkan sebaran kesalahan per kategori. Seluruh tiga '
  'berkas PPJB di data uji menjadi false positive, dan 12 dari 17 berkas '
  'PKR PT juga alarm palsu. Sebaliknya, satu-satunya false negative pada '
  'PKR PT dan satu pada Kuasa menunjukkan kategori berfrekuensi rendah lebih '
  'sering terlewat. Model menghukum kategori besar dan mengabaikan kategori '
  'kecil, persis seperti yang ditunjukkan SHAP global.')
import json as _json
_r = _json.loads((PROYEK / 'tugas_11' / 'hasil' / 'tambahan.json').read_text())['rincian_kategori']
baris = [['Kategori', 'n', 'TP', 'TN', 'FP', 'FN']]
for x in _r:
    baris.append([x['kategori'], x['n'], x['tp'], x['tn'], x['fp'], x['fn']])
TABLE(baris, lebar=[2.8, 0.7, 0.7, 0.7, 0.7, 0.7], font=6.2,
      tengah=(1, 2, 3, 4, 5),
      caption='TABEL XI. RINCIAN PREDIKSI PER KATEGORI AKTA PADA DATA UJI')
IMG(PROYEK / 'eksperimen_tugas_06' / 'hasil' / 'grafik' /
    '01_confusion_matrix_tuned.png',
    'Gambar 10. Confusion matrix Decision Tree tuned pada ambang 0,05.', 7.4)
IMG(PROYEK / 'eksperimen_tugas_06' / 'hasil' / 'grafik' / '02_roc_pr.png',
    'Gambar 11. Kurva ROC dan precision-recall Decision Tree tuned pada data '
    'uji.', 7.8)
P('Gambar 11 menegaskan bahwa ROC-AUC 0,413 dan PR-AUC 0,190 berada di bawah '
  '0,5, yang berarti kemampuan peringkat model pada data uji ini lemah. '
  'Kurva precision-recall memperlihatkan bahwa pada ambang rendah model masih '
  'dapat menangkap sebagian besar kasus positif dengan konsekuensi precision '
  'rendah. Kombinasi ini menjelaskan mengapa ROC-AUC rendah tidak otomatis '
  'berarti model tidak berguna untuk penyaringan awal, asalkan ambang dan '
  'biaya kesalahan dinyatakan eksplisit.')
IMG(G / 'fig_calibration.png',
    'Gambar 12. Kurva kalibrasi probabilitas DT tuned, MLP Regularized, dan '
    'HGB pada data uji.', 7.6)
P('Gambar 12 menunjukkan probabilitas ketiga model belum terkalibrasi sempurna, '
  'terutama karena hanya tersedia empat bin kuantil pada 34 berkas. MLP '
  'cenderung memberi probabilitas lebih tinggi daripada proporsi aktual, '
  'sedangkan Decision Tree menghasilkan nilai diskret per daun. Kurva ini '
  'memperkuat alasan memakai ambang operasional dan bukan probabilitas mentah '
  'sebagai dasar keputusan.')

SUB('G. Pembahasan Kritis dan Implikasi')
P('Hasil ini memperkuat temuan Shwartz-Ziv dan Armon [5] serta survei [6], '
  '[7] bahwa model pohon masih kompetitif pada data tabular kecil. MLP '
  'regularized mampu menyamai ROC-AUC Decision Tree (0,426 berbanding 0,413) '
  'dan sedikit unggul pada PR-AUC (0,245 berbanding 0,190), tetapi kalah pada '
  'F1 dan recall dengan variasi antar-seed yang besar. Pada 21 contoh '
  'positif, kapasitas tambahan jaringan saraf tidak terbayar; regularization '
  'memang menstabilkan kurva loss, tetapi tidak menciptakan informasi yang '
  'tidak ada pada fitur.')
P('Temuan tentang ambang sejalan dengan literatur [3], [4], [8], [9]. '
  'Decision Tree default unggul pada F1 di ambang 0,50, tetapi recall-nya '
  'hanya 0,143; setelah ambang diturunkan ke 0,05, recall naik ke 0,714. '
  'Analisis biaya menunjukkan Decision Tree tuned menang pada rasio FN:FP '
  '5:1 sampai 20:1. Ini mengingatkan bahwa pemilihan model tidak dapat '
  'dipisahkan dari fungsi biaya mitra.')
P('Kontribusi paling kritis adalah audit XAI. Berbeda dari studi XAI pada '
  'kredit [10], kesehatan [11], atau deteksi intrusi [12] yang umumnya '
  'menyoroti fitur domain, di sini fitur beban kerja justru bernilai nol. '
  'Model sepenuhnya bersandar pada kategori akta, hari, dan bulan. Tanpa '
  'pemeriksaan SHAP/LIME, tim mungkin hanya melaporkan F1 0,378 dan menaikkan '
  'kompleksitas model, padahal akar masalahnya ada pada desain fitur. Ini '
  'menunjukkan XAI dapat berfungsi sebagai mekanisme kontrol mutu, bukan '
  'sekadar visualisasi.')
P('Implikasi praktisnya adalah prioritas pengembangan harus bergeser dari '
  'algoritma ke data. Kantor perlu mencatat antrean harian, jam masuk, dan '
  'beban kerja per kategori; model berikutnya harus diuji apakah kontribusi '
  'beban kerja naik di atas 20% dan apakah recall pada SLA pendek meningkat. '
  'Ambang per kategori dan override manual untuk SLA ≤ 7 hari dapat '
  'diterapkan lebih cepat daripada menunggu model baru.')
P('Ancaman validitas perlu dinyatakan. Validitas internal terancam oleh '
  'ukuran uji 34 berkas dan 7 positif; validitas eksternal terbatas pada satu '
  'kantor; validitas konstruk terancam oleh label biner yang menyamakan '
  'keterlambatan 1 dan 30 hari; validitas kesimpulan dibatasi oleh satu '
  'pembagian data, meskipun validasi silang lima lipatan dan interval '
  'bootstrap telah dilaporkan. Penelitian lanjutan perlu data lintas kantor '
  'dan label yang mempertimbangkan besaran keterlambatan.')

P('Perbandingan dengan literatur juga menunjukkan bahwa hasil kami bukan '
  'anomali. Pada data tabular kecil, model pohon sering mengalahkan jaringan '
  'saraf karena mampu menangkap interaksi lokal tanpa membutuhkan banyak '
  'parameter [5]–[7]. Sebaliknya, pada data besar dan fitur kaya, ensemble '
  'boosting dan jaringan saraf dapat unggul [20]. Temuan kami menegaskan '
  'bahwa pemilihan model harus mengikuti karakter data, bukan tren '
  'algoritma.')
P('Dari sudut pandang mitra, hasil ini memberi tiga pesan. Pertama, jangan '
  'menambah kompleksitas model sebelum data beban kerja dicatat dengan '
  'benar. Kedua, ambang keputusan harus dibahas bersama staf karena rasio '
  'biaya FN:FP menentukan model mana yang dipilih. Ketiga, penjelasan '
  'prediksi harus ditampilkan bersama skor, agar staf dapat menilai apakah '
  'alasan model masuk akal. Ketiga pesan ini dapat diterapkan tanpa menunggu '
  'model baru dan menjadi bekal untuk pengembangan dashboard pada tahap '
  'berikutnya.')
P('Akhirnya, penelitian ini menunjukkan nilai metodologis dari melaporkan '
  'hasil negatif. Deep learning tidak menang, dan itu disampaikan apa '
  'adanya. Yang lebih penting, audit XAI menemukan cacat desain yang tidak '
  'terlihat dari tabel metrik. Sikap ini sejalan dengan praktik riset yang '
  'baik: model bukan hanya dinilai dari skornya, tetapi dari apakah ia '
  'belajar hal yang benar.')

SUB('H. Uji Ketahanan (Bootstrap)')
P('Untuk menggambarkan ketidakpastian pada 34 berkas uji, interval '
  'kepercayaan bootstrap dihitung dengan resampling 2.000 kali. Gambar 13 '
  'menunjukkan rentang yang lebar: F1 0,187–0,452 dan recall 0,429–1,000. '
  'Lebar interval ini konsekuensi langsung dari ukuran sampel dan jumlah '
  'positif yang kecil, sehingga angka titik tidak boleh dibaca sebagai '
  'presisi berlebihan. Meskipun demikian, arah temuan utama—rendahnya '
  'precision dan dominasi kalender—tetap konsisten pada seluruh resampel.')
IMG(G / 'fig_forest.png',
    'Gambar 13. Interval kepercayaan bootstrap 95% untuk metrik utama pada '
    'data uji.', 7.6)

SUB('I. Keterbatasan')
P('Pertama, data uji hanya 34 berkas dengan 7 positif; satu perubahan '
  'prediksi menggeser recall 14,3 poin persen. Kedua, fitur beban kerja '
  'tidak terpakai sehingga model tidak memiliki jalur untuk menangkap '
  'keterlambatan yang disebabkan antrean atau SLA ketat. Ketiga, probabilitas '
  'model kasar karena merupakan proporsi kelas di daun (misalnya 1/22 atau '
  '3/5). Keempat, label biner menyamakan keterlambatan 1 hari dan 30 hari. '
  'Kelima, XAI dihitung pada fitur hasil encoding sehingga kategori terpecah '
  'menjadi beberapa kolom. Keenam, LIME bersifat stokastik; SHAP tetap '
  'menjadi acuan utama. Semua keterbatasan ini dinyatakan terbuka dan '
  'menjadi dasar agenda perbaikan pada penelitian lanjutan.')

# ------------------------------------------------------------ IV
H('IV. KESIMPULAN')
P('Penelitian ini menunjukkan bahwa pada data administrasi notaris yang kecil '
  'dan tidak seimbang, Decision Tree terpangkas yang dikalibrasi tetap lebih '
  'berguna secara operasional daripada Deep Learning. Decision Tree tuned '
  'mencapai recall 0,714 pada ambang 0,05 dan biaya kesalahan terendah pada '
  'tiga rasio FN:FP, sedangkan MLP Regularized berhenti pada recall 0,657 '
  'dengan variasi antar-seed yang besar. Keunggulan model klasik di sini '
  'bersifat praktis, bukan absolut.')
P('Kontribusi utama bukan skor, melainkan bukti bahwa audit XAI dapat '
  'mengungkap shortcut fitur. Kelima kesalahan kritis dijelaskan oleh '
  'kalender dan kategori, sementara SLA dan antrean tidak pernah dipakai. '
  'Temuan ini mengubah arah pengembangan dari "mencari algoritma yang lebih '
  'rumit" menjadi "memperbaiki desain fitur dan tata kelola ambang". '
  'Rekomendasi operasional yang diturunkan mencakup ambang per kategori, '
  'override manual untuk SLA ≤ 7 hari, kewajiban fitur beban kerja, audit '
  'drift SHAP bulanan, dan tampilan penjelasan di dashboard.')
P('Bagi praktisi, urutan tindakan yang disarankan adalah: (1) mencatat '
  'antrean dan jam masuk secara konsisten, (2) menetapkan ambang per '
  'kategori berdasarkan diskusi biaya dengan staf, (3) memasang override '
  'manual untuk SLA pendek, dan (4) menampilkan alasan prediksi di dashboard. '
  'Urutan ini memungkinkan perbaikan operasional berjalan sebelum model baru '
  'dilatih.')
P('Keterbatasan utama adalah ukuran sampel, label biner, dan satu kantor. '
  'Penelitian lanjutan akan menambah fitur beban kerja, memakai ambang per '
  'kategori, menguji validasi lintas kantor, dan memantau drift SHAP sebelum '
  'model dipakai rutin. Repositori kode dan data tersedia pada tautan yang '
  'dicantumkan di halaman repositori kelompok.')

H('UCAPAN TERIMA KASIH')
P('Penulis mengucapkan terima kasih kepada Kantor Notaris & PPAT Aries '
  'Buwana atas akses data dan diskusi domain, serta kepada Universitas Nusa '
  'Mandiri atas dukungan lingkungan komputasi.')

H('KONFLIK KEPENTINGAN')
P('Para penulis menyatakan tidak ada konflik kepentingan finansial maupun '
  'pribadi yang dapat memengaruhi hasil penelitian ini.')

H('PENDANAAN')
P('Penelitian ini tidak menerima pendanaan eksternal; seluruh biaya '
  'komputasi ditanggung penulis.')

H('DEKLARASI PENGGUNAAN ALAT AI')
P('Selama penyiapan naskah, penulis menggunakan alat bantu AI untuk '
  'penyuntingan bahasa dan pemeriksaan konsistensi. Seluruh desain '
  'eksperimen, eksekusi kode, interpretasi, dan angka divertifikasi oleh '
  'penulis; alat AI tidak dipakai untuk memfabrikasi data.')

H('KONTRIBUSI PENULIS')
P('Konseptualisasi: MRS, DNC. Metodologi: MRS, DH. Perangkat lunak dan '
  'analisis formal: MRS, DH. Kurasi data: DNC. Penulisan draf: MRS, DNC. '
  'Penelaahan dan penyuntingan: DH, IS. Supervisi: IS. Semua penulis '
  'memeriksa dan menyetujui versi final.')

H('KETERSEDIAAN DATA DAN KODE')
P('Data mentah tidak dapat dipublikasikan karena merupakan rekapitulasi '
  'internal kantor mitra. Kode eksperimen, konfigurasi, dan hasil agregat '
  'tersedia pada repositori kelompok di GitHub dan disertakan dalam paket '
  'kode final. Peneliti lain dapat mereplikasi pipeline menggunakan data '
  'sendiri dengan mengganti berkas masukan pada folder data.')

H('DAFTAR PUSTAKA')
refs = [
    '[1] I. Y. Agustin and G. Anand, "Proposing notaries\' deed digitalization '
    'in Indonesia: A legal perspective," Lentera Hukum, vol. 8, no. 1, '
    'pp. 49–72, 2021, doi: 10.19184/ejlh.v8i1.21375.',
    '[2] L. Schoonbee, W. Moore, and J. H. van Vuuren, "A machine-learning '
    'approach towards solving the invoice payment prediction problem," South '
    'African Journal of Industrial Engineering, vol. 33, no. 4, pp. 126–146, '
    '2022, doi: 10.7166/33-4-2726.',
    '[3] J. L. Leevy, J. M. Johnson, J. Hancock, and T. M. Khoshgoftaar, '
    '"Threshold optimization and random undersampling for imbalanced credit '
    'card data," Journal of Big Data, vol. 10, no. 1, Art. no. 58, 2023, doi: '
    '10.1186/s40537-023-00738-z.',
    '[4] R. N. Mekhaldi, J. L. Fleck, and X. Xie, "Threshold-aware Bayesian '
    'optimization for imbalanced healthcare classification," Intelligent '
    'Systems with Applications, vol. 32, Art. no. 200751, 2026, doi: '
    '10.1016/j.iswa.2026.200751.',
    '[5] R. Shwartz-Ziv and A. Armon, "Tabular data: Deep learning is not all '
    'you need," Information Fusion, vol. 81, pp. 84–90, 2022, doi: '
    '10.1016/j.inffus.2021.11.011.',
    '[6] V. Borisov et al., "Deep neural networks and tabular data: A survey," '
    'IEEE Transactions on Neural Networks and Learning Systems, vol. 35, '
    'no. 6, pp. 7499–7519, 2024, doi: 10.1109/TNNLS.2022.3229161.',
    '[7] S. Somvanshi, S. Das, S. A. Javed, G. Antariksa, and A. Hossain, "A '
    'survey on tabular data: From tree-based methods to tabular deep '
    'learning," ACM Computing Surveys, vol. 58, no. 16, pp. 1–45, 2026, doi: '
    '10.1145/3807777.',
    '[8] I. Araf, A. Idri, and I. Chairi, "Cost-sensitive learning for '
    'imbalanced medical data: A review," Artificial Intelligence Review, '
    'vol. 57, no. 4, Art. no. 80, 2024, doi: 10.1007/s10462-023-10652-8.',
    '[9] I. D. Mienye and Y. Sun, "Performance analysis of cost-sensitive '
    'learning methods with application to imbalanced medical data," '
    'Informatics in Medicine Unlocked, vol. 25, Art. no. 100690, 2021, doi: '
    '10.1016/j.imu.2021.100690.',
    '[10] A. Gramegna and P. Giudici, "SHAP and LIME: An evaluation of '
    'discriminative power in credit risk," Frontiers in Artificial '
    'Intelligence, vol. 4, Art. no. 752558, 2021, doi: '
    '10.3389/frai.2021.752558.',
    '[11] R. O. Alabi, M. S. Elmusrati, I. V. V. Leivo, A. Almangush, and '
    'A. A. Mäkitie, "Machine learning explainability in nasopharyngeal cancer '
    'survival using LIME and SHAP," Scientific Reports, vol. 13, no. 1, '
    'Art. no. 8984, 2023, doi: 10.1038/s41598-023-35795-0.',
    '[12] D. Gaspar, P. V. S. Silva, and C. Silva, "Explainable AI for '
    'intrusion detection systems: LIME and SHAP applicability on multi-layer '
    'perceptron," IEEE Access, vol. 12, pp. 30164–30175, 2024, doi: '
    '10.1109/ACCESS.2024.3368377.',
    '[13] P. P. Angelov, E. A. Soares, R. Jiang, N. I. Arnold, and '
    'P. M. Atkinson, "Explainable artificial intelligence: An analytical '
    'review," Wiley Interdisciplinary Reviews: Data Mining and Knowledge '
    'Discovery, vol. 11, no. 5, Art. no. e1424, 2021, doi: 10.1002/widm.1424.',
    '[14] D. L. Minh, H. Wang, Y. Li, and T. N. Nguyen, "Explainable '
    'artificial intelligence: A comprehensive review," Artificial '
    'Intelligence Review, vol. 55, no. 5, pp. 3503–3568, 2022, doi: '
    '10.1007/s10462-021-10088-y.',
    '[15] T. Akiba, S. Sano, T. Yanase, T. Ohta, and M. Koyama, "Optuna: A '
    'next-generation hyperparameter optimization framework," in Proc. 25th '
    'ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining, 2019, '
    'pp. 2623–2631, doi: 10.1145/3292500.3330701.',
    '[16] X. Xiao et al., "An interpretable model for landslide '
    'susceptibility assessment based on Optuna hyperparameter optimization," '
    'Geomatics, Natural Hazards and Risk, vol. 15, no. 1, Art. no. 2347421, '
    '2024, doi: 10.1080/19475705.2024.2347421.',
    '[17] D. Wijayanto, R. Marco, A. Sidauruk, and M. Sulistiyono, "The effect '
    'of SMOTE and Optuna hyperparameter optimization on TabNet performance for '
    'heart disease classification," Jurnal Sisfokom (Sistem Informasi dan '
    'Komputer), vol. 14, no. 2, pp. 156–164, 2025, doi: '
    '10.32736/sisfokom.v14i2.2348.',
    '[18] L. Breiman, "Random forests," Machine Learning, vol. 45, no. 1, '
    'pp. 5–32, 2001, doi: 10.1023/A:1010933404324.',
    '[19] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting '
    'model predictions," in Advances in Neural Information Processing Systems, '
    'vol. 30, 2017, pp. 4765–4774.',
    '[20] S. Lessmann, B. Baesens, H.-V. Seow, and L. C. Thomas, '
    '"Benchmarking state-of-the-art classification algorithms for credit '
    'scoring: An update of research," European Journal of Operational '
    'Research, vol. 247, no. 1, pp. 124–136, 2015, doi: '
    '10.1016/j.ejor.2015.05.030.',
]
for ref in refs:
    p = P(ref, size=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0,
          after=1, line=1.0)
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.first_line_indent = Cm(-0.5)

DOC.core_properties.title = ('Deteksi Dini Keterlambatan Penyelesaian Akta '
                             'Menggunakan Decision Tree Terpangkas dengan '
                             'Optimasi Optuna dan Audit Explainable AI')
DOC.core_properties.author = ('Muhammad Rizqi Saputra; Dian Nur Cahya; '
                              'Dicky Handia; Irwansyah Saputra')
DOC.core_properties.subject = 'Full Paper Tugas 13 - Kelompok 02'
DOC.save(str(OUT))
print('DOCX:', OUT)
