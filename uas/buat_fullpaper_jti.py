#!/usr/bin/env python3
"""Full paper UAS versi Jurnal Teknologi Informasi (JTI) Universitas Teuku Umar."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
OUT = BASE / 'UAS_FullPaper_ML_Kelompok_02_NOTARIS_PPAT_JTI.docx'
G = PROYEK / 'tugas_13' / 'gambar'
F = json.loads((PROYEK / 'tugas_12' / 'hasil' / 'final_tabel.json').read_text())
E = json.loads((PROYEK / 'tugas_12' / 'hasil' / 'error5.json').read_text())
TNR = 'Times New Roman'

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.54)
sec.bottom_margin = Cm(2.54)
sec.left_margin = Cm(2.54)
sec.right_margin = Cm(2.54)


def P(text='', size=11, bold=False, italic=False,
      align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0.75, before=0, after=4,
      line=1.0):
    p = doc.add_paragraph()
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
    return P(text, size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
             indent=0, before=8, after=3)


def IMG(path, caption, cm=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(path), width=Cm(cm))
    P(caption, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=6)


def TABLE(data, lebar, caption, font=9, tengah=()):
    P(caption, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
      before=4, after=2)
    t = doc.add_table(rows=len(data), cols=len(data[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            sel = t.cell(i, j)
            sel.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = sel.paragraphs[0]
            r = p.add_run(str(v))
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
    P('', size=3, after=2)
    return t


def angka(x, n=3):
    return f'{x:.{n}f}'.replace('.', ',')


# ------------------------------------------------------------------ HEADER
tbl = doc.add_table(rows=1, cols=2)
tbl.style = 'Table Grid'
tbl.cell(0, 0).text = 'Jurnal Teknologi Informasi'
tbl.cell(0, 1).text = 'Terbit online pada laman: http://jurnal.utu.ac.id/index.php/jti'
for c in tbl.rows[0].cells:
    for p in c.paragraphs:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = TNR
            r.font.size = Pt(9)
P('', size=4, after=0)

P('Deteksi Dini Keterlambatan Penyelesaian Akta Menggunakan Decision Tree '
  'Terpangkas dengan Optimasi Optuna dan Audit Explainable AI: Studi Kasus '
  'Kantor Notaris & PPAT Aries Buwana', size=14, bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, before=6, after=6)
P('Muhammad Rizqi Saputra¹, Dian Nur Cahya¹, Dicky Handia¹, '
  'Dr. Irwansyah Saputra, M.Kom.²', size=10,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('¹Program Studi Informatika, Fakultas Teknologi Informasi, Universitas Nusa '
  'Mandiri, Jakarta, Indonesia\n²Dosen Pengampu, Universitas Nusa Mandiri, '
  'Jakarta, Indonesia', size=9, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
  after=1)
P('Email: 12250158@nusamandiri.ac.id*', size=9,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=6)

# abstract box (simple)
P('ABSTRAK', size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
  before=4, after=2)
P('Keterlambatan administrasi di kantor notaris dan PPAT umumnya ditangani '
  'secara reaktif, padahal setiap akta memiliki tenggat layanan. Penelitian '
  'ini membangun pipeline bebas kebocoran pada 169 berkas akta (33 terlambat, '
  '19,5%) dari Kantor Notaris & PPAT Aries Buwana. Enam model klasik dan dua '
  'varian MLP dibandingkan pada pembagian identik (135 latih, 34 uji) dengan '
  'validasi silang lima lipatan. Decision Tree terpangkas dioptimasi dengan 30 '
  'trial Optuna TPE; ambang dipilih dari prediksi out-of-fold memakai F2 lalu '
  'dikunci. TreeSHAP dan LIME menjelaskan perilaku global dan lokal. Decision '
  'Tree tertuning mencapai recall 0,714 dan macro F1 0,378 pada ambang 0,05, '
  'sedangkan Histogram Gradient Boosting memperoleh ROC-AUC tertinggi (0,529) '
  'tetapi tidak menandai keterlambatan pada ambang 0,50. Deep learning tidak '
  'mengungguli model klasik (macro F1 0,339). Pada rasio biaya FN:FP 10:1, '
  'Decision Tree tertuning paling murah (39 berbanding 42,2 dan 70). Audit XAI '
  'menemukan shortcut sistematis: fitur beban kerja menyumbang 0% total '
  '|SHAP|, sedangkan kategori akta, hari, dan bulan menyumbang 100%; kelima '
  'kesalahan kritis dipicu sinyal kalender dan kategori, bukan SLA.',
  size=9.5, indent=0, after=3)
P('Kata Kunci: akta notaris; prediksi keterlambatan; decision tree; Optuna; '
  'kalibrasi ambang; explainable AI; SHAP; LIME', size=9.5, indent=0, after=6)

# ------------------------------------------------------------------ 1
H('1. Pendahuluan')
P('Kantor Notaris dan Pejabat Pembuat Akta Tanah (PPAT) menghasilkan akta '
  'otentik yang menjadi dasar peralihan hak, pendirian badan usaha, dan '
  'perbuatan hukum lain. Setiap berkas memiliki tenggat layanan yang berbeda '
  'menurut jenis dan kompleksitasnya, sementara prioritas kerja harian masih '
  'ditentukan pengalaman staf. Digitalisasi dokumen notaris telah dibahas dari '
  'sisi hukum [1], tetapi kajian yang mengukur risiko keterlambatan berkas '
  'secara kuantitatif masih terbatas.')
P('Pada data mitra, 33 dari 169 berkas (19,5%) melewati tenggat layanan. '
  'Ketidakseimbangan ini membuat akurasi menyesatkan: model yang selalu '
  'memprediksi tepat waktu memperoleh akurasi 80,5% tetapi recall nol. Dampak '
  'keterlambatan bersifat asimetris karena satu berkas yang lolos dapat '
  'merugikan klien, bank, dan reputasi kantor, sedangkan satu alarm palsu '
  'hanya menambah pemeriksaan manual.')
P('Literatur prediksi keterlambatan banyak berasal dari domain pembayaran '
  'faktur dan kredit. Schoonbee dkk. [2] memprediksi keterlambatan pembayaran '
  'faktur, sedangkan Leevy dkk. [3] dan Mekhaldi dkk. [4] menyoroti optimasi '
  'ambang pada data tidak seimbang. Domain notaris berbeda: jumlah data kecil, '
  'fitur didominasi kategori akta dan kalender, serta label ditentukan aturan '
  'SLA yang eksplisit.')
P('Perdebatan deep learning pada data tabular juga belum selesai. Shwartz-Ziv '
  'dan Armon [5] menunjukkan model pohon tetap unggul pada data tabular '
  'berukuran kecil, sejalan dengan survei Borisov dkk. [6] dan Somvanshi dkk. '
  '[7]. Tinjauan cost-sensitive learning [8], [9] menegaskan ambang optimal '
  'bergantung pada biaya kesalahan. SHAP dan LIME telah dipakai pada kredit '
  '[10], kesehatan [11], dan deteksi intrusi [12], serta ditinjau secara '
  'metodologis [13], [14], tetapi jarang dipakai mengaudit apakah model '
  'memakai fitur yang benar secara domain. Padahal XAI paling bernilai ketika '
  'mengungkap jalan pintas yang tidak terlihat dari metrik agregat.')
P('Optuna TPE [15] telah diterapkan pada berbagai domain [16], [17] dan '
  'efisien untuk anggaran trial terbatas. Decision Tree dipilih karena '
  'interpretabilitasnya, sementara Random Forest [18] menjadi pembanding '
  'ensemble. Untuk interpretasi lokal, SHAP [19] memberi kontribusi aditif '
  'eksak pada model pohon, sedangkan LIME memberi surrogate linear pada '
  'sekitar sampel. Perbandingan dengan benchmark kredit [20] dilakukan secara '
  'kontekstual karena skala dan fitur berbeda.')
P('Penelitian ini menjawab empat pertanyaan: seberapa baik model klasik dan '
  'deep learning memisahkan berkas terlambat; apakah optimasi Optuna dan '
  'kalibrasi ambang meningkatkan kegunaan operasional; fitur apa yang '
  'sebenarnya dipakai model menurut SHAP dan LIME; dan rekomendasi apa yang '
  'dapat diturunkan untuk mitra. Kontribusi utamanya adalah pipeline bebas '
  'kebocoran yang dapat direproduksi, komparasi delapan model dengan analisis '
  'biaya, serta audit XAI yang menemukan bahwa fitur beban kerja sama sekali '
  'tidak dipakai.')

# ------------------------------------------------------------------ 2
H('2. Metodologi Penelitian')
P('Dataset berasal dari rekapitulasi internal Kantor Notaris & PPAT Aries '
  'Buwana periode 18 April 2024 sampai 12 Oktober 2026 sebanyak 169 berkas '
  'dan 10 atribut mentah. Label ditetapkan deterministik: terlambat = 1 bila '
  'selisih tanggal selesai dan tanggal masuk lebih besar daripada sla_hari. '
  'Hasilnya 33 positif (19,5%) dan 136 negatif. Durasi penyelesaian 2–33 hari '
  '(rata-rata 10,54), sedangkan SLA 5–40 hari dengan median 14. Tabel 1 '
  'merangkum atribut yang dipakai.')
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
], lebar=[4.0, 3.4, 4.2, 4.2], font=8.5,
   caption='Tabel 1. Atribut dataset dan ringkasan statistik')

P('Fitur dibentuk transformer khusus. Antrean berjalan dihitung dari histori '
  'berkas yang tanggal masuknya lebih awal dan belum selesai saat berkas baru '
  'masuk; histori hanya diambil dari data latih tempat transformer di-fit. '
  'Bulan didekomposisi menjadi sinus dan kosinus, hari masuk dijadikan '
  'kategori, dan indikator RUPS diturunkan dari tgl_rups. Setelah One-Hot '
  'Encoding, dimensi masukan menjadi 25 fitur. Seluruh imputer, encoder, dan '
  'StandardScaler di-fit hanya pada data latih; data validasi dan uji hanya '
  'ditransformasi. SMOTE tidak dipakai karena 21 contoh positif tidak cukup '
  'untuk sampel sintetis yang realistis; ketidakseimbangan ditangani dengan '
  'pos_weight 4,14 pada BCEWithLogitsLoss untuk MLP dan ambang untuk model '
  'klasik.')
P('Pembagian data mengikuti Proposal UTS: 135 berkas latih (26 positif) dan '
  '34 berkas uji (7 positif) dengan stratifikasi dan random_state 42. Data '
  'uji dikunci dan hanya dievaluasi sekali. Untuk MLP, data latih dipecah '
  'menjadi 108 latih dan 27 validasi guna early stopping dan pemilihan '
  'ambang. Gambar 1 merangkum alur penelitian.')
IMG(G / 'fig1_pipeline.png', 'Gambar 1. Alur penelitian dari data hingga audit XAI', 11.5)

P('Enam model klasik dilatih: Logistic Regression, Decision Tree default, '
  'Random Forest (300 pohon) [18], Gradient Boosting, dan Histogram Gradient '
  'Boosting. Decision Tree dioptimasi dengan Optuna TPE [15] selama 30 trial '
  'dan Stratified 5-Fold Cross Validation; objective-nya macro F1. Trial '
  'terbaik (#13) memakai gini, max_depth 6, min_samples_leaf 3, '
  'min_samples_split 16, ccp_alpha 0,003536, max_features log2, dan '
  'class_weight None, dengan macro F1 CV 0,5532. Dua varian MLP diuji dengan '
  'PyTorch: baseline (25–32–16–1, tanpa BatchNorm/Dropout, Adam, 80 epoch) dan '
  'regularized (25–64–32–1, BatchNorm, Dropout 0,4/0,3, AdamW weight decay '
  '1e-3, early stopping patience 20), keduanya lima seed.')
P('Ambang dipilih dari prediksi out-of-fold data latih dengan F2 maksimum '
  'karena false negative lebih mahal; prosedur ini menghasilkan ambang 0,05. '
  'Metrik yang dilaporkan adalah macro F1, ROC-AUC, PR-AUC, recall, dan waktu '
  'inferensi per berkas (median 300 prediksi). Biaya kesalahan dihitung '
  'C = FN × r + FP untuk rasio r = 5, 10, dan 20. TreeSHAP [19] dipakai untuk '
  'menjelaskan model pohon pada 34 berkas uji, baik global maupun lokal. '
  'Karena model bekerja pada fitur hasil encoding, nilai SHAP diagregasi per '
  'kelompok: kategori akta, hari masuk, siklus bulan, dan beban kerja. LIME '
  'dijalankan pada indeks yang sama dengan 3.000 sampel perturbasi; '
  'stabilitasnya diuji pada tiga seed. Lima kasus lokal dipilih: satu true '
  'positive, dua false negative, dan dua false positive.')

# ------------------------------------------------------------------ 3
H('3. Hasil dan Pembahasan')
P('Tabel 2 menyajikan delapan model pada 34 berkas uji yang sama. Tidak ada '
  'model yang melewati ROC-AUC 0,53, sehingga masalah utama bukan pada '
  'algoritma melainkan pada kualitas fitur. Histogram Gradient Boosting (HGB) '
  'memperoleh ROC-AUC tertinggi (0,529) dan PR-AUC 0,233, tetapi pada ambang '
  '0,50 recall-nya nol. Decision Tree default memiliki macro F1 tertinggi '
  '(0,444) pada ambang 0,50, tetapi hanya menemukan satu dari tujuh '
  'keterlambatan. Decision Tree tuned menurunkan ambang ke 0,05 sehingga F1 '
  'turun menjadi 0,378 dan recall naik ke 0,714. Pertukaran ini disengaja: '
  'satu berkas terlambat yang lolos lebih mahal daripada beberapa pemeriksaan '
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
TABLE(baris, lebar=[5.2, 2.0, 2.0, 2.0, 2.0, 1.6], font=8.5,
      tengah=(1, 2, 3, 4, 5),
      caption='Tabel 2. Komparasi final delapan model pada 34 berkas uji')
P('Deep learning tidak unggul. MLP Regularized memperoleh macro F1 0,339, '
  'ROC-AUC 0,426, dan PR-AUC 0,245; PR-AUC-nya lebih tinggi daripada Decision '
  'Tree tuned (0,190), tetapi F1 dan recall lebih rendah dan variasi '
  'antar-seed besar (F1 0,17–0,62). Temuan ini sejalan dengan [5]–[7] bahwa '
  'pada data tabular kecil model pohon lebih efisien secara sampel. Dari sisi '
  'waktu, Decision Tree hanya 0,20–0,31 ms per berkas, MLP 0,10–0,19 ms, HGB '
  '1,94 ms, dan Random Forest 34,06 ms karena mengevaluasi 300 pohon.')
IMG(G / 'fig2_dashboard.png',
    'Gambar 2. Dashboard komparasi: metrik, kurva biaya, dan profil model', 15.5)

P('Karena mitra tidak memakai F1 secara langsung, confusion matrix '
  'diterjemahkan menjadi biaya relatif. Pada rasio FN:FP = 10:1, Decision '
  'Tree tuned mencatat biaya 39 (2 × 10 + 19), MLP Regularized 42,2 '
  '(2,4 × 10 + 18,2), dan HGB 70 (7 × 10 + 0). Decision Tree tuned menang '
  'pada ketiga rasio (Tabel 3). HGB yang unggul pada ROC-AUC justru paling '
  'mahal karena ambang 0,50 tidak menandai satu pun keterlambatan. Hasil ini '
  'memperkuat literatur cost-sensitive [8], [9] bahwa pemilihan model harus '
  'memakai fungsi biaya mitra, bukan metrik agregat.')
TABLE([
    ['Model (ambang)', 'FN', 'FP', '5:1', '10:1', '20:1'],
    ['DT tuned (0,05)', '2', '19', '29', '39', '59'],
    ['MLP Regularized (0,39)', '2,4', '18,2', '30,2', '42,2', '66,2'],
    ['Histogram GB (0,50)', '7', '0', '35', '70', '140'],
], lebar=[5.2, 1.6, 1.6, 1.6, 1.6, 1.6], font=8.5,
   tengah=(1, 2, 3, 4, 5),
   caption='Tabel 3. Biaya relatif kesalahan pada tiga rasio FN:FP')

P('Perbandingan dengan SOTA dilakukan kontekstual karena dataset, label, dan '
  'skala berbeda. Lessmann dkk. [20] melaporkan AUC 0,75–0,90 pada delapan '
  'dataset kredit, sedangkan penelitian ini memperoleh 0,41–0,53. '
  'Kesenjangan itu wajar: data hanya 169 baris, 21 positif pada data latih, '
  'dan fitur beban kerja tidak terpakai. Sebaliknya, temuan tentang '
  'pentingnya PR-AUC pada kelas langka [3] dan ambang optimal yang bukan 0,50 '
  '[4] terkonfirmasi: recall naik dari 0 menjadi 0,714 ketika ambang digeser.')
TABLE([
    ['Studi', 'Dataset', 'Metrik', 'Gap terhadap penelitian ini'],
    ['Lessmann dkk. [20]', '8 dataset kredit', 'AUC 0,75–0,90',
     'Data besar dan fitur kaya; AUC kami 0,41–0,53'],
    ['Leevy dkk. [3]', 'Kredit, tidak seimbang', 'PR-AUC lebih informatif',
     'Kami melaporkan PR-AUC 0,18–0,25'],
    ['Mekhaldi dkk. [4]', 'Kesehatan, ambang', 'Ambang optimal ≠ 0,50',
     'F2 OOF 0,05 menaikkan recall ke 0,714'],
], lebar=[3.4, 3.6, 3.8, 5.0], font=8.5,
   caption='Tabel 4. Perbandingan kontekstual dengan SOTA')

P('Gambar 3 menunjukkan agregasi mean |SHAP| per kelompok fitur. Seluruh '
  'kontribusi berasal dari kategori akta (36,5%), hari masuk (35,6%), dan '
  'siklus bulan (27,9%); fitur sla_hari, antrean_berjalan, jumlah_penghadap, '
  'dan ada_rups bernilai nol karena tidak pernah dipilih sebagai titik '
  'pemisah. Kontribusi fitur terbesar hanya 17,6%, jauh di bawah ambang '
  'bahaya 80%, sehingga tidak ada indikasi kebocoran data melalui satu '
  'fitur. Namun, model mempelajari "kapan berkas masuk" dan "akta jenis apa", '
  'bukan "seberapa berat pekerjaannya". Ini shortcut kalender: jalan pintas '
  'yang berkorelasi dengan label pada data latih tetapi tidak menjelaskan '
  'sebab keterlambatan.')
IMG(G / 'fig4_grup.png',
    'Gambar 3. Agregasi mean |SHAP| per kelompok fitur', 13.0)

P('Lima kasus kritis diringkas pada Tabel 5. Kasus TP BRK_0167 (Keputusan '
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
for item in E:
    top = '; '.join(f'{n} {v:+.2f}'.replace('.', ',')
                    for n, v in item['shap_top3'][:2])
    baris.append([item['label'] + ' ' + item['id'],
                  f"{item['kategori']}; SLA {item['sla']}; durasi {item['durasi']}",
                  top, 'Kalender/kategori, bukan SLA'])
TABLE(baris, lebar=[2.8, 4.4, 4.6, 3.6], font=8.2,
      caption='Tabel 5. Lima kasus error kritis dan pemicu XAI')
P('Pola yang muncul sistematis: kelima kasus, baik benar maupun salah, '
  'dijelaskan kalender dan kategori; tidak satu pun oleh SLA atau antrean. '
  'LIME memberi kesimpulan serupa; kesepakatan top-5 SHAP dan LIME rata-rata '
  '0,518 (Jaccard), dan LIME stabil pada tiga seed. Perbedaan lokal wajar '
  'karena SHAP eksak terhadap baseline, sedangkan LIME melatih surrogate '
  'linear pada perturbasi acak.')
IMG(G / 'fig6_case_FN1.png',
    'Gambar 4. Kasus FN BRK_0001: (A) SHAP Waterfall dan (B) LIME', 15.0)

P('Keterbatasan penelitian ini perlu dinyatakan terbuka. Data uji hanya 34 '
  'berkas dengan 7 positif sehingga satu perubahan prediksi menggeser recall '
  '14,3 poin persen. Fitur beban kerja tidak terpakai sehingga model tidak '
  'memiliki jalur untuk menangkap keterlambatan akibat antrean atau SLA '
  'ketat. Probabilitas model kasar karena merupakan proporsi kelas di daun, '
  'label biner menyamakan keterlambatan 1 dan 30 hari, dan XAI dihitung pada '
  'fitur hasil encoding. LIME bersifat stokastik; SHAP tetap menjadi acuan '
  'utama. Semua keterbatasan ini menjadi dasar agenda perbaikan berikutnya.')

# ------------------------------------------------------------------ 4
H('4. Kesimpulan')
P('Pada data administrasi notaris yang kecil dan tidak seimbang, Decision '
  'Tree terpangkas yang dikalibrasi tetap lebih berguna secara operasional '
  'daripada Deep Learning. Decision Tree tuned mencapai recall 0,714 pada '
  'ambang 0,05 dan biaya kesalahan terendah pada tiga rasio FN:FP, sedangkan '
  'MLP Regularized berhenti pada recall 0,657 dengan variasi antar-seed yang '
  'besar. Keunggulan model klasik di sini bersifat praktis, bukan absolut.')
P('Kontribusi utama bukan skor, melainkan bukti bahwa audit XAI dapat '
  'mengungkap shortcut fitur. Kelima kesalahan kritis dijelaskan oleh kalender '
  'dan kategori, sementara SLA dan antrean tidak pernah dipakai. Temuan ini '
  'mengubah arah pengembangan dari mencari algoritma yang lebih rumit menjadi '
  'memperbaiki desain fitur dan tata kelola ambang. Rekomendasi operasional '
  'mencakup ambang per kategori, override manual untuk SLA ≤ 7 hari, '
  'kewajiban fitur beban kerja, audit drift SHAP bulanan, dan tampilan '
  'penjelasan di dashboard.')
P('Penelitian lanjutan akan menambah fitur beban kerja, memakai ambang per '
  'kategori, menguji validasi lintas kantor, dan memantau drift SHAP sebelum '
  'model dipakai rutin.')

H('Ucapan Terima Kasih')
P('Penulis mengucapkan terima kasih kepada Kantor Notaris & PPAT Aries Buwana '
  'atas akses data dan diskusi domain, serta kepada Universitas Nusa Mandiri '
  'atas dukungan lingkungan komputasi.')

H('Daftar Pustaka')
refs = [
    'I. Y. Agustin and G. Anand, “Proposing notaries’ deed digitalization in Indonesia: A legal perspective,” Lentera Hukum, vol. 8, no. 1, pp. 49–72, 2021, doi: 10.19184/ejlh.v8i1.21375.',
    'L. Schoonbee, W. Moore, and J. H. van Vuuren, “A machine-learning approach towards solving the invoice payment prediction problem,” South African Journal of Industrial Engineering, vol. 33, no. 4, pp. 126–146, 2022, doi: 10.7166/33-4-2726.',
    'J. L. Leevy, J. M. Johnson, J. Hancock, and T. M. Khoshgoftaar, “Threshold optimization and random undersampling for imbalanced credit card data,” Journal of Big Data, vol. 10, no. 1, Art. no. 58, 2023, doi: 10.1186/s40537-023-00738-z.',
    'R. N. Mekhaldi, J. L. Fleck, and X. Xie, “Threshold-aware Bayesian optimization for imbalanced healthcare classification,” Intelligent Systems with Applications, vol. 32, Art. no. 200751, 2026, doi: 10.1016/j.iswa.2026.200751.',
    'R. Shwartz-Ziv and A. Armon, “Tabular data: Deep learning is not all you need,” Information Fusion, vol. 81, pp. 84–90, 2022, doi: 10.1016/j.inffus.2021.11.011.',
    'V. Borisov et al., “Deep neural networks and tabular data: A survey,” IEEE Transactions on Neural Networks and Learning Systems, vol. 35, no. 6, pp. 7499–7519, 2024, doi: 10.1109/TNNLS.2022.3229161.',
    'S. Somvanshi, S. Das, S. A. Javed, G. Antariksa, and A. Hossain, “A survey on tabular data: From tree-based methods to tabular deep learning,” ACM Computing Surveys, vol. 58, no. 16, pp. 1–45, 2026, doi: 10.1145/3807777.',
    'I. Araf, A. Idri, and I. Chairi, “Cost-sensitive learning for imbalanced medical data: A review,” Artificial Intelligence Review, vol. 57, no. 4, Art. no. 80, 2024, doi: 10.1007/s10462-023-10652-8.',
    'I. D. Mienye and Y. Sun, “Performance analysis of cost-sensitive learning methods with application to imbalanced medical data,” Informatics in Medicine Unlocked, vol. 25, Art. no. 100690, 2021, doi: 10.1016/j.imu.2021.100690.',
    'A. Gramegna and P. Giudici, “SHAP and LIME: An evaluation of discriminative power in credit risk,” Frontiers in Artificial Intelligence, vol. 4, Art. no. 752558, 2021, doi: 10.3389/frai.2021.752558.',
    'R. O. Alabi, M. S. Elmusrati, I. V. V. Leivo, A. Almangush, and A. A. Mäkitie, “Machine learning explainability in nasopharyngeal cancer survival using LIME and SHAP,” Scientific Reports, vol. 13, no. 1, Art. no. 8984, 2023, doi: 10.1038/s41598-023-35795-0.',
    'D. Gaspar, P. V. S. Silva, and C. Silva, “Explainable AI for intrusion detection systems: LIME and SHAP applicability on multi-layer perceptron,” IEEE Access, vol. 12, pp. 30164–30175, 2024, doi: 10.1109/ACCESS.2024.3368377.',
    'P. P. Angelov, E. A. Soares, R. Jiang, N. I. Arnold, and P. M. Atkinson, “Explainable artificial intelligence: An analytical review,” Wiley Interdisciplinary Reviews: Data Mining and Knowledge Discovery, vol. 11, no. 5, Art. no. e1424, 2021, doi: 10.1002/widm.1424.',
    'D. L. Minh, H. Wang, Y. Li, and T. N. Nguyen, “Explainable artificial intelligence: A comprehensive review,” Artificial Intelligence Review, vol. 55, no. 5, pp. 3503–3568, 2022, doi: 10.1007/s10462-021-10088-y.',
    'T. Akiba, S. Sano, T. Yanase, T. Ohta, and M. Koyama, “Optuna: A next-generation hyperparameter optimization framework,” in Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data Mining, 2019, pp. 2623–2631, doi: 10.1145/3292500.3330701.',
    'X. Xiao et al., “An interpretable model for landslide susceptibility assessment based on Optuna hyperparameter optimization,” Geomatics, Natural Hazards and Risk, vol. 15, no. 1, Art. no. 2347421, 2024, doi: 10.1080/19475705.2024.2347421.',
    'D. Wijayanto, R. Marco, A. Sidauruk, and M. Sulistiyono, “The effect of SMOTE and Optuna hyperparameter optimization on TabNet performance for heart disease classification,” Jurnal Sisfokom (Sistem Informasi dan Komputer), vol. 14, no. 2, pp. 156–164, 2025, doi: 10.32736/sisfokom.v14i2.2348.',
    'L. Breiman, “Random forests,” Machine Learning, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.',
    'S. M. Lundberg and S.-I. Lee, “A unified approach to interpreting model predictions,” in Advances in Neural Information Processing Systems, vol. 30, 2017, pp. 4765–4774.',
    'S. Lessmann, B. Baesens, H.-V. Seow, and L. C. Thomas, “Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research,” European Journal of Operational Research, vol. 247, no. 1, pp. 124–136, 2015, doi: 10.1016/j.ejor.2015.05.030.',
]
for i, ref in enumerate(refs, 1):
    p = P(f'[{i}] {ref}', size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0,
          after=2)
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.7)

doc.core_properties.title = ('UAS Full Paper - Deteksi Dini Keterlambatan '
                             'Penyelesaian Akta - Kelompok 02')
doc.core_properties.author = ('Muhammad Rizqi Saputra; Dian Nur Cahya; '
                              'Dicky Handia; Irwansyah Saputra')
doc.save(str(OUT))
print('DOCX:', OUT)
