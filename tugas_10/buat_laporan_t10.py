#!/usr/bin/env python3
"""Menyusun Laporan Tugas 10 Kelompok 02 dari template resmi."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
TEMPLATE = BASE / 'template_tugas_10.docx'
OUT = BASE / 'Tugas_10_Kelompok_02_NOTARIS_PPAT.docx'
H = json.loads((BASE / 'hasil' / 'metrik.json').read_text())
G = BASE / 'gambar'

NAMA = [('Muhammad Rizqi Saputra', '12250158', 'Koordinator & arsitektur model'),
        ('Dian Nur Cahya', '12250162', 'Preprocessing & pipeline anti-leakage'),
        ('Dicky Handia', '12250161', 'Training, learning curve & evaluasi')]
REPO = ('https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02')

TNR = 'Calibri'


def fmt(p, text='', size=10.5, bold=False, italic=False,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.0, space_before=0,
        space_after=6, line=1.15):
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    run = p.add_run(text)
    run.font.name = TNR
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    pf = p.paragraph_format
    pf.alignment = align
    pf.left_indent = None
    pf.first_line_indent = Cm(indent) if indent else None
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    return p


def par_baru(anchor):
    el = OxmlElement('w:p')
    anchor._p.addnext(el)
    return Paragraph(el, anchor._parent)


def sisip(anchor, blok):
    kursor = anchor
    for b in blok:
        jenis = b[0]
        if jenis in ('p', 'h'):
            p = par_baru(kursor)
            fmt(p, b[1], bold=(jenis == 'h'), indent=(0 if jenis == 'h' else 1.0),
                align=(WD_ALIGN_PARAGRAPH.LEFT if jenis == 'h'
                       else WD_ALIGN_PARAGRAPH.JUSTIFY),
                space_before=(8 if jenis == 'h' else 0))
        elif jenis == 'b':
            p = par_baru(kursor)
            fmt(p, '• ' + b[1], indent=0)
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
        elif jenis == 'n':
            p = par_baru(kursor)
            fmt(p, b[1], indent=0)
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
        elif jenis == 'img':
            p = par_baru(kursor)
            fmt(p, '', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
                space_before=6, space_after=2)
            p.add_run().add_picture(str(b[1]), width=Cm(b[2]))
        elif jenis == 'cap':
            p = par_baru(kursor)
            fmt(p, b[1], size=9, italic=True,
                align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=10)
        kursor = p
    return kursor


def ganti(anchor, blok):
    jenis = blok[0][0]
    if jenis in ('p', 'h'):
        fmt(anchor, blok[0][1], bold=(jenis == 'h'), indent=(0 if jenis == 'h' else 1.0),
            align=(WD_ALIGN_PARAGRAPH.LEFT if jenis == 'h'
                   else WD_ALIGN_PARAGRAPH.JUSTIFY),
            space_before=(8 if jenis == 'h' else 0))
    else:
        fmt(anchor, '', indent=0, space_after=0)
    return sisip(anchor, blok[1:])


def cari(teks, mulai=0):
    for p in DOC.paragraphs[mulai:]:
        if p.text.strip().startswith(teks):
            return p
    raise LookupError(teks[:50])


def isi(t, data, lebar=None, font=8.5, tengah=()):
    while len(t.rows) < len(data):
        t.add_row()
    while len(t.rows) > len(data):
        t._tbl.remove(t.rows[-1]._tr)
    for i, baris in enumerate(data):
        for j, nilai in enumerate(baris):
            sel = t.cell(i, j)
            sel.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            fmt(sel.paragraphs[0], str(nilai), size=font, bold=(i == 0),
                align=(WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or j in tengah)
                       else WD_ALIGN_PARAGRAPH.LEFT),
                indent=0, space_before=1, space_after=1, line=1.0)
            if i == 0:
                tcPr = sel._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:val'), 'clear')
                shd.set(qn('w:fill'), 'DCE6F1')
                tcPr.append(shd)
            if lebar:
                sel.width = Cm(lebar[j])
    t.alignment = WD_TABLE_ALIGNMENT.CENTER


def tambah_kolom(t, judul):
    grid = t._tbl.tblGrid
    kolom = grid.findall(qn('w:gridCol'))
    baru = OxmlElement('w:gridCol')
    baru.set(qn('w:w'), kolom[0].get(qn('w:w')))
    grid.append(baru)
    for baris in t.rows:
        tc = baris.cells[-1]._tc
        tc_baru = OxmlElement('w:tc')
        tc_baru.append(OxmlElement('w:tcPr'))
        p = OxmlElement('w:p')
        tc_baru.append(p)
        tc.addnext(tc_baru)
    for i, baris in enumerate(t.rows):
        sel = baris.cells[-1]
        fmt(sel.paragraphs[0], judul if i == 0 else '', size=8.5,
            bold=(i == 0), align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
            space_before=1, space_after=1, line=1.0)
        if i == 0:
            tcPr = sel._tc.get_or_add_tcPr()
            shd = OxmlElement('w:shd')
            shd.set(qn('w:val'), 'clear')
            shd.set(qn('w:fill'), 'DCE6F1')
            tcPr.append(shd)


def tabel_setelah(anchor, data, lebar, caption):
    cap = par_baru(anchor)
    fmt(cap, caption, size=9, italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=6, space_after=3)
    t = DOC.add_table(rows=len(data), cols=len(data[0]))
    t.style = 'Table Grid'
    cap._p.addnext(t._tbl)
    isi(t, data, lebar=lebar, font=8.5,
        tengah=tuple(range(1, len(data[0]))))
    return t


def kunci_tabel():
    for t in DOC.tables:
        prev = t._tbl.getprevious()
        if prev is not None and prev.tag == qn('w:p'):
            Paragraph(prev, DOC).paragraph_format.keep_with_next = True
        for i, row in enumerate(t.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement('w:cantSplit'))
            if i < len(t.rows) - 1:
                for sel in row.cells:
                    for par in sel.paragraphs:
                        par.paragraph_format.keep_with_next = True


def nomor_halaman():
    for sec in DOC.sections:
        for p in sec.footer.paragraphs:
            fmt(p, '', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=0)
            run = p.add_run()
            run.font.name = TNR
            run.font.size = Pt(9)
            f1 = OxmlElement('w:fldChar')
            f1.set(qn('w:fldCharType'), 'begin')
            it = OxmlElement('w:instrText')
            it.set(qn('xml:space'), 'preserve')
            it.text = ' PAGE '
            f2 = OxmlElement('w:fldChar')
            f2.set(qn('w:fldCharType'), 'end')
            run._r.append(f1)
            run._r.append(it)
            run._r.append(f2)


DOC = Document(str(TEMPLATE))
T0, T1, T2, T3, T4, T5 = DOC.tables

# ------------------------------------------------------------------ A
t0 = T0
isi(t0, [
    ['Parameter Identitas', 'Isian Kelompok'],
    ['Nomor Kelompok & Kelas', 'Kelompok 02 — Kelas 12.8A.12'],
    ['Objek Riset / Dataset', 'Kantor Notaris & PPAT Aries Buwana, Jakarta Barat — '
     '169 berkas akta (33 terlambat, 19,5%)'],
    ['Jalur Deep Learning', 'Jalur A: Tabular MLP (klasifikasi biner)'],
    ['Framework & Environment', 'PyTorch 2.2.2 (CPU), Python 3.12, scikit-learn 1.9.1'],
    ['Tautan Notebook / GitHub', REPO],
    ['Tanggal Pengumpulan', '26 November 2026 — sebelum 23.59 WIB'],
], lebar=[5.4, 11.6], font=9, tengah=())

p2 = Paragraph(t0._tbl.getnext(), DOC)
fmt(p2, 'Laporan ini mendokumentasikan eksperimen Deep Learning pada jalur tabular '
        'sebagai kelanjutan Proposal UTS Kelompok 02. Model yang diuji adalah '
        'Multi-Layer Perceptron (MLP) dengan dua konfigurasi, lalu dibandingkan '
        'secara head-to-head dengan model Classical ML terbaik pada UTS, yaitu '
        'Decision Tree hasil Optuna.')

t1 = T1
isi(t1, [
    ['No', 'NIM', 'Nama Lengkap Anggota', 'Peran Teknis pada Tugas 10'],
    ['1', '12250158', 'Muhammad Rizqi Saputra', 'Koordinator & arsitektur model'],
    ['2', '12250162', 'Dian Nur Cahya', 'Preprocessing & pipeline anti-leakage'],
    ['3', '12250161', 'Dicky Handia', 'Training, learning curve & evaluasi'],
], lebar=[1.1, 2.8, 6.0, 7.1], font=9, tengah=(0, 1))

# ------------------------------------------------------------------ B
p = cari('[Jelaskan dimensi dataset')
ganti(p, [
    ('p', 'Dataset yang dipakai identik dengan Proposal UTS: 169 berkas akta dari '
          'Kantor Notaris & PPAT Aries Buwana, dengan 33 berkas terlambat '
          '(19,5%) dan 136 berkas tepat waktu. Label dibentuk dari aturan yang '
          'sama, yaitu terlambat = 1 bila selisih tanggal selesai dan tanggal '
          'masuk lebih besar daripada SLA berkas. Tidak ada baris yang '
          'ditambahkan, dihapus, atau diubah nilainya.'),
    ('p', 'Fitur dibentuk oleh transformer yang sama dengan Tugas 06, yaitu enam '
          'fitur numerik (jumlah penghadap, SLA, antrean berjalan, indikator '
          'RUPS, sinus bulan, kosinus bulan) dan dua fitur kategorikal (kategori '
          'akta dan hari masuk). Setelah One-Hot Encoding, dimensi masukan '
          'menjadi 25 fitur. Seluruh imputer, encoder, dan StandardScaler '
          'di-fit hanya pada 108 data latih; validation dan test hanya '
          'ditransformasi.'),
    ('p', 'Data uji 34 berkas dikunci sejak awal dan hanya dipakai satu kali pada '
          'evaluasi akhir. Data latih 135 berkas dipecah lagi menjadi 108 train '
          'dan 27 validation dengan stratifikasi dan random_state 42, sehingga '
          'proporsi kelas pada validation tetap terjaga. Validation dipakai untuk '
          'early stopping dan pemilihan ambang; test tidak pernah dipakai untuk '
          'kedua keperluan tersebut.'),
    ('p', 'Ketidakseimbangan kelas ditangani melalui pos_weight pada '
          'BCEWithLogitsLoss sebesar 4,14 (87 negatif dibagi 21 positif pada '
          'data latih). Pendekatan ini dipilih agar bobot kelas masuk langsung '
          'ke fungsi loss tanpa membuat data sintetis, sehingga data asli tetap '
          'utuh dan dapat diaudit.'),
])

sisip(cari('Ketidakseimbangan kelas ditangani'), [
    ('h', 'Checklist zero data leakage'),
    ('b', 'Pembagian train/validation/test dilakukan sebelum imputer, encoder, '
          'dan scaler di-fit.'),
    ('b', 'FiturNotaris di-fit pada 108 data latih; histori antrean untuk '
          'validation dan test berasal dari data latih, bukan dari dirinya '
          'sendiri.'),
    ('b', 'StandardScaler, SimpleImputer, dan OneHotEncoder memakai '
          'fit_transform() hanya pada train; validation dan test memakai '
          'transform().'),
    ('b', 'Early stopping dan pemilihan ambang memakai validation set; test set '
          'hanya dievaluasi satu kali di akhir.'),
    ('b', 'Tidak ada SMOTE atau augmentasi sintetis; ketidakseimbangan '
          'ditangani dengan pos_weight pada fungsi loss.'),
])

tabel_setelah(cari('Ketidakseimbangan kelas ditangani'), [
    ['Kelompok Fitur', 'Jumlah', 'Rincian'],
    ['Numerik', '6', 'jumlah_penghadap, sla_hari, antrean_berjalan, ada_rups, '
     'bulan_sin, bulan_cos'],
    ['Kategorikal — kategori akta', '14', 'PKR_PT, AJB_Saham, Waris_Wasiat, '
     'Kuasa, PPJB, Perjanjian_Lain, Lainnya, Pendirian_PT, Perjanjian_Hutang, '
     'Keputusan_Yayasan, Pendirian_Lain, Perubahan_CV, Pendirian_Yayasan, '
     'Pendirian_CV'],
    ['Kategorikal — hari masuk', '5', 'Senin, Selasa, Rabu, Kamis, Jumat'],
    ['Total setelah One-Hot Encoding', '25', 'Dimensi masukan lapisan pertama MLP'],
], lebar=[5.0, 2.0, 10.0],
   caption='Sebaran fitur setelah pra-pemrosesan (fit hanya pada data latih).')

t2 = T2
isi(t2, [
    ['Partisi Data', 'Jumlah Sampel', 'Proporsi (%)', 'Keterangan Preprocessing'],
    ['Training Set', '108 (21 positif)', '63,9%',
     'fit_transform() imputer, OneHotEncoder, dan StandardScaler'],
    ['Validation Set', '27 (5 positif)', '16,0%',
     'transform() saja; early stopping dan pemilihan ambang'],
    ['Test Set', '34 (7 positif)', '20,1%',
     'transform() saja; dikunci hingga evaluasi akhir'],
], lebar=[3.0, 3.2, 2.4, 8.4], font=9, tengah=(1, 2))

# ------------------------------------------------------------------ C
p = cari('[Uraikan arsitektur dua konfigurasi')
ganti(p, [
    ('p', 'Dua konfigurasi MLP diuji dengan protokol data yang sama. Varian 1 '
          '(DL-Baseline) adalah jaringan feedforward sederhana tanpa BatchNorm '
          'dan tanpa Dropout, dilatih dengan Adam selama 80 epoch tetap. Varian '
          'ini mewakili pendekatan "langsung jadi" yang sering dipakai sebagai '
          'titik awal, sekaligus memperlihatkan risiko overfitting pada data '
          'kecil.'),
    ('p', 'Varian 2 (DL-Regularized) menambahkan BatchNorm1d setelah setiap '
          'lapisan linear, Dropout 0,4 dan 0,3, optimizer AdamW dengan weight '
          'decay 1e-3, serta Early Stopping dengan patience 20 dan pemulihan '
          'bobot terbaik. Bobot terbaik dipilih berdasarkan kombinasi PR-AUC '
          'validasi dan validation loss, karena PR-AUC lebih sensitif pada kelas '
          'minoritas yang hanya berjumlah lima pada validation.'),
    ('p', 'Kedua varian memakai aktivasi ReLU pada lapisan tersembunyi dan satu '
          'neuron keluaran dengan Sigmoid (diimplementasikan melalui '
          'BCEWithLogitsLoss agar numerik lebih stabil). Jumlah neuron sengaja '
          'kecil: 32 dan 16 untuk baseline, 64 dan 32 untuk varian regularized. '
          'Pada 21 contoh positif, jaringan yang lebih besar hanya menambah '
          'parameter tanpa bukti generalisasi.'),
])

t3 = T3
isi(t3, [
    ['Komponen Arsitektur', 'Varian 1: DL-Baseline', 'Varian 2: DL-Regularized'],
    ['Tipe Model', 'MLP feedforward', 'MLP + BatchNorm + Dropout'],
    ['Struktur Layer & Neuron', 'Input 25 -> 32 -> 16 -> 1',
     'Input 25 -> 64 -> 32 -> 1'],
    ['Aktivasi & Output', 'ReLU tersembunyi; Sigmoid keluaran',
     'ReLU tersembunyi; Sigmoid keluaran'],
    ['Regularisasi', 'Tanpa Dropout; weight decay 0',
     'BatchNorm1d + Dropout 0,4/0,3; weight decay 1e-3'],
    ['Loss & Optimizer', 'BCEWithLogitsLoss (pos_weight 4,14) + Adam lr 3e-4',
     'BCEWithLogitsLoss (pos_weight 4,14) + AdamW lr 3e-4'],
    ['Batch, Epoch & Early Stop', 'Batch 8; 80 epoch; tanpa early stopping',
     'Batch 8; maks 200 epoch; patience 20; restore best'],
    ['Total Parameter Trainable', '1.377', '3.969'],
], lebar=[4.4, 6.2, 6.4], font=8.5, tengah=())

# ------------------------------------------------------------------ D
p = cari('[Tempelkan tangkapan layar / grafik Learning Curve')
ganti(p, [
    ('p', 'Gambar 1 menampilkan kurva training loss, validation loss, dan Macro '
          'F1 validasi untuk kedua varian pada seed 42, yaitu seed yang juga '
          'dipakai untuk menyimpan bobot model. Garis vertikal menandai epoch '
          'dengan bobot terbaik menurut kriteria validasi.'),
    ('p', 'Pada MLP Baseline, training loss turun dari 1,126 menjadi 0,681, '
          'tetapi validation loss justru naik dari 1,110 menjadi 1,358 setelah '
          'epoch ke-14. Jarak antara kedua kurva melebar, tanda overfitting yang '
          'jelas: model menghafal 21 contoh positif pada data latih dan '
          'kehilangan kemampuan generalisasi. Bobot terbaik tercatat pada epoch '
          '13,6, jauh sebelum pelatihan berhenti di epoch 80.'),
    ('p', 'Pada MLP Regularized, training loss turun lebih lambat (1,104 menjadi '
          '0,948) dan validation loss bergerak stabil di sekitar 1,09. Early '
          'Stopping menghentikan pelatihan pada epoch 27,6 dengan bobot terbaik '
          'di epoch 7,6. BatchNorm menstabilkan distribusi aktivasi, sedangkan '
          'Dropout dan weight decay mencegah model menghafal. Pola ini sesuai '
          'diagnosis "good fit": kedua kurva berdekatan dan tidak ada lonjakan '
          'validation loss.'),
    ('p', 'Perbedaan panjang pelatihan juga informatif. Baseline membutuhkan 80 '
          'epoch dan tetap memburuk, sedangkan varian regularized berhenti '
          'sekitar sepertiga epoch maksimum. Artinya, Early Stopping bekerja '
          'sebagaimana mestinya dan menghemat sekitar 65 persen waktu komputasi '
          'dibanding memaksa pelatihan sampai epoch maksimum.'),
])

p = cari('[ TEMPEL GRAFIK LEARNING CURVE')
fmt(p, '', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=4,
    space_after=2)
p.add_run().add_picture(str(G / 'learning_curve.png'), width=Cm(16.2))
sisip(p, [
    ('cap', 'Gambar 1 Learning curve kedua varian: (baris atas) train dan validation '
            'loss, (baris bawah) Macro F1 validasi per epoch.'),
])

# ------------------------------------------------------------------ E
p = cari('[Bandingkan kinerja kedua varian Deep Learning')
ganti(p, [
    ('p', 'Tabel 4 membandingkan empat model pada test set yang sama: Decision '
          'Tree terbaik dari UTS (dilatih pada 135 berkas), Decision Tree yang '
          'dilatih ulang pada 108 berkas agar setara, MLP Baseline, dan MLP '
          'Regularized. Angka MLP adalah rata-rata lima seed (42, 2024, 7, 123, '
          '321) beserta simpangan bakunya. Ambang setiap model dipilih dari '
          'validation, bukan dari test.'),
])

t4 = T4
tambah_kolom(t4, 'Recall Kelas 1')
b = H['mlp_baseline']
r = H['mlp_reguler']
dt = H['dt_uts_135']
dt2 = H['dt_108']


def f(x, n=3):
    return f'{x:.{n}f}'.replace('.', ',')


isi(t4, [
    ['Model', 'Akurasi', 'F1-Macro', 'PR-AUC', 'ROC-AUC',
     'Waktu Train (detik)', 'Recall Kelas 1'],
    ['Best Classical ML UTS (Decision Tree, 135 train)',
     f(dt['accuracy']), f(dt['macro_f1']), f(dt['pr_auc']), f(dt['roc_auc']),
     '0,21', f(dt['recall'])],
    ['Decision Tree retrain (108 train)', f(dt2['accuracy']),
     f(dt2['macro_f1']), f(dt2['pr_auc']), f(dt2['roc_auc']),
     '0,19', f(dt2['recall'])],
    ['MLP Baseline (108 train, 5 seed)',
     f'{f(b["accuracy"])} ± {f(b["accuracy_std"])}',
     f'{f(b["macro_f1"])} ± {f(b["macro_f1_std"])}',
     f'{f(b["pr_auc"])} ± {f(b["pr_auc_std"])}',
     f'{f(b["roc_auc"])} ± {f(b["roc_auc_std"])}',
     f'{f(b["waktu"], 2)}',
     f'{f(b["recall"])} ± {f(b["recall_std"])}'],
    ['MLP Regularized (108 train, 5 seed)',
     f'{f(r["accuracy"])} ± {f(r["accuracy_std"])}',
     f'{f(r["macro_f1"])} ± {f(r["macro_f1_std"])}',
     f'{f(r["pr_auc"])} ± {f(r["pr_auc_std"])}',
     f'{f(r["roc_auc"])} ± {f(r["roc_auc_std"])}',
     f'{f(r["waktu"], 2)}',
     f'{f(r["recall"])} ± {f(r["recall_std"])}'],
], lebar=[4.6, 2.3, 2.3, 2.0, 2.0, 2.0, 2.1], font=8, tengah=(1, 2, 3, 4, 5, 6))

p = Paragraph(t4._tbl.getnext(), DOC)
fmt(p, 'Catatan: ambang dipilih dari validation (F2 maksimum). Decision Tree UTS '
       'memakai ambang 0,05 hasil OOF Tugas 06; Decision Tree retrain memakai '
       'ambang 0,02; MLP Baseline 0,39; MLP Regularized 0,39 (rata-rata lima '
       'seed).', size=8.5, italic=True, indent=0, space_after=8)

tabel_setelah(cari('Catatan: ambang dipilih'), [
    ['Seed', 'Macro F1', 'Recall', 'ROC-AUC', 'PR-AUC'],
] + [[str(x['seed']), f(x['macro_f1']), f(x['recall']), f(x['roc_auc']),
      f(x['pr_auc'])] for x in H['per_seed_reguler']],
   lebar=[2.4, 3.2, 3.2, 3.2, 3.2],
   caption='Variasi hasil MLP Regularized pada lima seed (test set yang sama).')

p = cari('[ TEMPEL CONFUSION MATRIX')
fmt(p, '', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=4,
    space_after=2)
p.add_run().add_picture(str(G / 'confusion_matrix.png'), width=Cm(8.6))
kursor = sisip(p, [
    ('cap', 'Gambar 2 Confusion matrix MLP Regularized pada test set (seed 2024, '
            'F1 median dari lima seed).'),
    ('p', 'Gambar 2 memperlihatkan pola kesalahan varian regularized pada seed '
          'median. Model menandai 13 berkas sebagai berisiko: 3 benar-benar '
          'terlambat dan 10 alarm palsu, sementara 4 keterlambatan lain lolos. '
          'Pola ini berbeda dari ensemble lima seed yang mencapai recall 1,00 '
          'dengan 24 alarm palsu. Perbedaan antar-seed sebesar ini menunjukkan '
          'ketidakstabilan model pada 21 contoh positif.'),
    ('img', G / 'perbandingan.png', 15.2),
    ('cap', 'Gambar 3 Perbandingan Macro F1, recall kelas terlambat, dan PR-AUC '
            'antara Classical ML dan dua varian MLP.'),
    ('p', 'Gambar 3 merangkum trade-off utama. Decision Tree tetap unggul pada '
          'Macro F1 (0,378 berbanding 0,339), sedangkan MLP Regularized unggul '
          'tipis pada ROC-AUC (0,427 berbanding 0,413) dan PR-AUC (0,245 '
          'berbanding 0,190). Kemenangan pada PR-AUC berarti MLP lebih baik '
          'dalam memeringkat berkas berisiko, tetapi keunggulan itu belum '
          'terjemahkan menjadi F1 yang lebih tinggi karena precision rendah dan '
          'variasi antar-seed besar.'),
])

# ------------------------------------------------------------------ F
p = cari('1. Perbandingan Kinerja:')
ganti(p, [
    ('h', '1. Perbandingan Kinerja'),
    ('p', 'Deep Learning tidak mengungguli Classical ML pada metrik keputusan '
          'utama. Decision Tree dari UTS memperoleh Macro F1 0,378, sedangkan '
          'MLP Regularized 0,339 dan MLP Baseline 0,254. Bahkan ketika Decision '
          'Tree dilatih ulang pada 108 berkas yang sama, F1-nya tetap 0,294, '
          'masih di atas MLP Baseline dan hanya sedikit di bawah MLP '
          'Regularized. Dengan demikian, pada dataset ini pohon keputusan tetap '
          'menjadi pilihan utama.'),
    ('p', 'Namun, MLP Regularized unggul pada kemampuan peringkat: ROC-AUC '
          '0,427 berbanding 0,413 dan PR-AUC 0,245 berbanding 0,190. Artinya, '
          'skor probabilitas MLP lebih baik dalam mengurutkan berkas berisiko, '
          'tetapi ambang keputusan yang dipilih dari validation belum mampu '
          'mengubah peringkat itu menjadi precision yang memadai. Temuan ini '
          'konsisten dengan literatur bahwa pada data tabular kecil, model '
          'berbasis pohon lebih efisien secara sampel, sedangkan jaringan saraf '
          'memerlukan data lebih banyak untuk menstabilkan bobot.'),
    ('p', 'Penyebab teknisnya dapat diuraikan menjadi tiga. Pertama, hanya '
          'terdapat 21 contoh positif pada data latih, sehingga permukaan loss '
          'sangat landai dan bobot mudah terjebak pada solusi yang berbeda-beda '
          'antar-seed. Kedua, fitur didominasi kategori akta yang bersifat '
          'nominal; pohon dapat memisahkannya dengan satu split, sedangkan MLP '
          'harus mempelajari kombinasi bobot untuk 14 kategori. Ketiga, sinyal '
          'dari fitur numerik lemah (korelasi terhadap label di bawah 0,1), '
          'sehingga lapisan tersembunyi cenderung menghafal noise.'),
    ('h', '2. Analisis Error & Trade-off Komputasi'),
    ('p', 'Kesalahan dominan MLP adalah false positive. Rata-rata MLP '
          'Regularized menghasilkan 18,2 alarm palsu dan 2,4 false negative, '
          'dengan 22,8 alarm dari 34 berkas. Pada konfigurasi ensemble, model '
          'bahkan menandai seluruh 34 berkas (recall 1,00) dengan 24 alarm '
          'palsu. Sebaliknya, Decision Tree UTS menghasilkan 19 alarm palsu dan '
          '2 false negative dari 24 alarm. Jadi, keduanya memiliki jumlah alarm '
          'yang mirip, tetapi Decision Tree lebih seimbang antara precision dan '
          'recall.'),
    ('p', 'SMOTE tidak dipakai pada eksperimen ini. Dengan 21 contoh positif, '
          'generasi data sintetis berisiko menciptakan kombinasi kategori akta '
          'dan tanggal yang tidak pernah ada di kantor, sekaligus menambah '
          'bias bila ditempatkan sebelum pembagian data. pos_weight pada '
          'BCEWithLogitsLoss memberi pengaruh yang setara tanpa mengubah data '
          'asli, sehingga hasil tetap dapat diaudit.'),
    ('p', 'Dari sisi biaya komputasi, MLP Regularized membutuhkan 3,38 detik per '
          'model (rata-rata lima seed) dan MLP Baseline 5,97 detik, sedangkan '
          'Decision Tree hanya 0,21 detik. Rasio sekitar 16 sampai 28 kali lebih '
          'lambat belum termasuk waktu penyetelan arsitektur. Untuk kantor '
          'dengan 169 berkas dan kebutuhan pembaruan harian, selisih ini masih '
          'dapat diterima, tetapi tidak sepadan bila tidak diikuti kenaikan '
          'metrik keputusan.'),
    ('p', 'Ketidakstabilan antar-seed perlu dinyatakan terbuka. Macro F1 MLP '
          'Regularized berkisar 0,171 sampai 0,620 dan ROC-AUC 0,270 sampai '
          '0,661 pada lima seed. Rentang sebesar itu berarti satu kali '
          'pelatihan tidak cukup untuk menyimpulkan performa; diperlukan '
          'averaging beberapa seed atau validasi silang berulang. Sebaliknya, '
          'Decision Tree deterministik pada seed yang sama sehingga lebih mudah '
          'diaudit.'),
    ('h', '3. Rencana Tindak Lanjut Minggu 11 (Explainable AI)'),
    ('p', 'Model kandidat utama yang akan diinterpretasi adalah Decision Tree '
          'hasil Optuna, karena model ini tetap menjadi model dengan Macro F1 '
          'terbaik dan aturannya dapat dibaca langsung. Analisis SHAP akan '
          'dipakai untuk mengukur kontribusi fitur pada tingkat global dan '
          'lokal, khususnya pada berkas yang berstatus false negative. Sebagai '
          'pembanding, MLP Regularized akan diinterpretasi dengan KernelSHAP '
          'atau DeepSHAP untuk melihat apakah model menangkap pola yang sama '
          'atau justru bersandar pada fitur yang berbeda.'),
    ('p', 'Hasil perbandingan interpretasi tersebut akan menjadi bahan Bab IV '
          'manuskrip UAS: bukan hanya membandingkan skor, tetapi menjelaskan '
          'mengapa dua keluarga model berbeda mengambil keputusan pada berkas '
          'yang sama. Dengan begitu, kontribusi penelitian tetap terjaga '
          'meskipun Deep Learning tidak menang pada metrik utama.'),
])

# ------------------------------------------------------------------ G
p = cari('Kami menyatakan bahwa eksperimen Deep Learning')
fmt(p, p.text, indent=1.0, line=1.2)

t5 = T5
isi(t5, [
    ['No', 'NIM', 'Nama Mahasiswa', 'Verifikasi / Tanda Tangan'],
    ['1', '12250158', 'Muhammad Rizqi Saputra', '(....................)'],
    ['2', '12250162', 'Dian Nur Cahya', '(....................)'],
    ['3', '12250161', 'Dicky Handia', '(....................)'],
], lebar=[1.1, 2.8, 7.0, 6.1], font=9, tengah=(0, 1, 3))

# ------------------------------------------------------------------ Lampiran
anchor_lamp = Paragraph(t5._tbl.getnext(), DOC) if t5._tbl.getnext() is not None else cari('Kami menyatakan bahwa eksperimen Deep Learning')
sisip(anchor_lamp, [
    ('h', 'LAMPIRAN: STRUKTUR KODE & CARA MENJALANKAN'),
    ('p', 'Kode eksperimen tersedia di folder tugas_10 pada repositori GitHub '
          'kelompok. Berkas utama adalah eksperimen_mlp.py yang memuat seluruh '
          'alur dari pemuatan data sampai penyimpanan metrik, dan '
          'Kode_Tugas_10_Kelompok_02.ipynb yang menjalankan alur tersebut sel '
          'per sel.'),
    ('b', 'eksperimen_mlp.py — pelatihan dua varian MLP, lima seed, evaluasi, '
          'dan pembuatan grafik.'),
    ('b', 'Kode_Tugas_10_Kelompok_02.ipynb — notebook reproducible untuk Google '
          'Colab atau Jupyter lokal.'),
    ('b', 'hasil/metrik.json — seluruh angka mentah yang dipakai laporan.'),
    ('b', 'hasil/learning_curve_baseline.csv dan learning_curve_reguler.csv — '
          'riwayat loss per epoch.'),
    ('b', 'gambar/learning_curve.png, confusion_matrix.png, perbandingan.png — '
          'grafik 200 dpi.'),
    ('p', 'Cara menjalankan: pasang dependensi dari requirements_tugas_10.txt, '
          'lalu jalankan "python eksperimen_mlp.py" dari folder tugas_10. '
          'Seluruh seed, split, dan hyperparameter tertulis di dalam kode '
          'sehingga hasil dapat direproduksi.'),
])

for par in DOC.paragraphs:
    if par.style.name.startswith('Heading'):
        par.paragraph_format.keep_with_next = True
    if par._p.findall('.//' + qn('w:drawing')):
        par.paragraph_format.keep_with_next = True
kunci_tabel()

nomor_halaman()
DOC.core_properties.title = ('Tugas 10 - Deep Learning MLP - Kelompok 02 - '
                             'Kantor Notaris & PPAT Aries Buwana')
DOC.core_properties.author = 'Kelompok 02'
DOC.core_properties.subject = 'MLP vs Classical ML pada dataset keterlambatan akta'
DOC.save(str(OUT))
print('DOCX:', OUT)
