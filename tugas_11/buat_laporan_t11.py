#!/usr/bin/env python3
"""Laporan Tugas 11 Kelompok 02 — versi linear (urutan terkendali)."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / 'template_tugas_11.docx'
OUT = BASE / 'Tugas_11_Kelompok_02_NOTARIS_PPAT.docx'
X = json.loads((BASE / 'hasil' / 'xai.json').read_text())
T = json.loads((BASE / 'hasil' / 'tambahan.json').read_text())
G = BASE / 'gambar'
REPO = 'https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02'
TNR = 'Calibri'

DOC = Document(str(TEMPLATE))
BODY = DOC.element.body
for child in list(BODY.iterchildren()):
    if child.tag == qn('w:sectPr'):
        continue
    BODY.remove(child)


def P(text='', size=10.5, bold=False, italic=False,
      align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.0, before=0, after=6,
      line=1.15, font=TNR):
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
    return p


def H(text, size=14, before=10, after=4):
    return P(text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
             indent=0, before=before, after=after)


def SUB(text):
    return P(text, size=11, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
             indent=0, before=8, after=3)


def B(text):
    p = P('• ' + text, indent=0)
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    return p


def IMG(path, cm):
    p = DOC.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(cm))
    p.paragraph_format.keep_with_next = True
    return p


def CAP(text):
    prev = DOC.paragraphs[-1]
    if prev._p.findall('.//' + qn('w:drawing')):
        r = prev.add_run()
        r.add_break()
        r2 = prev.add_run(text)
        r2.font.name = TNR
        r2.font.size = Pt(9)
        r2.italic = True
        prev.paragraph_format.space_after = Pt(10)
        prev.paragraph_format.keep_together = True
        return prev
    return P(text, size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             indent=0, after=10)


def TABLE(data, lebar, caption=None, font=8.5, tengah=()):
    if caption:
        c = CAP(caption)
        c.paragraph_format.keep_with_next = True
        c.paragraph_format.space_before = Pt(6)
    t = DOC.add_table(rows=len(data), cols=len(data[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, baris in enumerate(data):
        for j, nilai in enumerate(baris):
            sel = t.cell(i, j)
            sel.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = sel.paragraphs[0]
            for r in list(p.runs):
                r._r.getparent().remove(r._r)
            run = p.add_run(str(nilai))
            run.font.name = TNR
            run.font.size = Pt(font)
            run.bold = (i == 0)
            p.paragraph_format.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if (i == 0 or j in tengah)
                else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            if i == 0:
                tcPr = sel._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:val'), 'clear')
                shd.set(qn('w:fill'), 'DCE6F1')
                tcPr.append(shd)
            sel.width = Cm(lebar[j])
    for i, row in enumerate(t.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if i < len(t.rows) - 1:
            for sel in row.cells:
                for par in sel.paragraphs:
                    par.paragraph_format.keep_with_next = True
    P('', size=4, after=0)
    return t


def KOTAK(judul, butir, fill='EAF1F7'):
    t = DOC.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    sel = t.cell(0, 0)
    tcPr = sel._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)
    p0 = sel.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    r = p0.add_run(judul)
    r.bold = True
    r.font.name = TNR
    r.font.size = Pt(10)
    p0.paragraph_format.space_after = Pt(3)
    for b in butir:
        pn = sel.add_paragraph()
        rn = pn.add_run('• ' + b)
        rn.font.name = TNR
        rn.font.size = Pt(9.5)
        pn.paragraph_format.left_indent = Cm(0.4)
        pn.paragraph_format.first_line_indent = Cm(-0.4)
        pn.paragraph_format.space_after = Pt(2)
        pn.paragraph_format.line_spacing = 1.1
    P('', size=4, after=0)
    return t


def MONO(teks):
    t = DOC.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    sel = t.cell(0, 0)
    tcPr = sel._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:fill'), 'F4F4F4')
    tcPr.append(shd)
    p0 = sel.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    r = p0.add_run(teks)
    r.font.name = 'Consolas'
    r.font.size = Pt(8)
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(2)
    p0.paragraph_format.line_spacing = 1.0
    P('', size=4, after=0)
    return t


def nomor():
    for sec in DOC.sections:
        p = sec.footer.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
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


# ------------------------------------------------------------------ JUDUL
P('LAPORAN TUGAS MINGGU KE-11: EXPLAINABLE AI (SHAP, LIME, / GRAD-CAM)',
  size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('MATA KULIAH: PEMBELAJARAN MESIN (S1 — KG.043.10.A) • UNIVERSITAS NUSA MANDIRI',
  size=11.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('Dosen Pengampu: Dr. Irwansyah Saputra, M.Kom. (NIP: 201909149) • '
  'Tenggat Mutlak (H-1): HARI KAMIS, 3 DESEMBER 2026, PUKUL 23:59 WIB',
  size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=12)

# ------------------------------------------------------------------ A
H('A. IDENTITAS KELOMPOK & MODEL PEMENANG YANG DIAUDIT')
TABLE([
    ['Parameter', 'Isian Kelompok'],
    ['Kelompok / Kelas', 'Kelompok 02 — 12.8A.12'],
    ['Nama Anggota & NIM', '1. Muhammad Rizqi Saputra (12250158)\n'
     '2. Dian Nur Cahya (12250162)\n3. Dicky Handia (12250161)'],
    ['Objek Riset Mitra & Dataset', 'Kantor Notaris & PPAT Aries Buwana — '
     '169 berkas akta, 25 fitur setelah encoding'],
    ['Model Pemenang (UTS vs T10)', 'Decision Tree tuned (UTS/Tugas 06): '
     'Macro F1 0,378; ROC-AUC 0,413; PR-AUC 0,190; ambang 0,05. '
     'Mengungguli MLP Tugas 10 (Macro F1 0,339).'],
    ['Metode XAI yang Diterapkan', 'TreeSHAP (global dan lokal) + LIME '
     'Tabular (validasi silang lokal)'],
    ['Tautan Notebook Reproducible', REPO + '/blob/main/tugas_11/'
     'Kode_Tugas_11_Kelompok_02.ipynb'],
], lebar=[5.2, 11.8], font=9)

P('Laporan ini membongkar mekanisme keputusan model pemenang, yaitu Decision '
  'Tree hasil Optuna yang menjadi model terbaik pada Proposal UTS. Fokus '
  'analisis bukan mengejar skor baru, melainkan memeriksa apakah alasan di '
  'balik prediksi masuk akal secara bisnis, di mana model keliru, dan apakah '
  'ada indikasi bias atau kebocoran data.', before=6)

KOTAK('Ringkasan Eksekutif', [
    'Tidak ada indikasi kebocoran data: fitur pasca-kejadian sudah dibuang dan '
    'kontribusi fitur terbesar hanya 17,6 persen.',
    'Model bersandar pada kategori akta (36,5%), hari masuk (35,6%), dan siklus '
    'bulan (27,9%); fitur beban kerja menyumbang 0 persen.',
    'TP BRK_0167, FN BRK_0001, dan FP BRK_0145 menunjukkan model benar atau '
    'salah karena kalender dan kategori, bukan karena SLA.',
    'Lima rekomendasi operasional disusun: ambang per kategori, override SLA '
    'pendek, dan audit drift SHAP bulanan.',
])

TABLE([
    ['Model', 'Macro F1', 'ROC-AUC', 'PR-AUC', 'Keputusan'],
    ['Decision Tree tuned (UTS/T06)', '0,378', '0,413', '0,190',
     'Model pemenang — diaudit dengan SHAP + LIME'],
    ['MLP Regularized (Tugas 10)', '0,339', '0,427', '0,245',
     'Pembanding; kalah pada F1 dan lebih tidak stabil'],
], lebar=[5.4, 2.4, 2.4, 2.4, 4.4], font=8.5, tengah=(1, 2, 3),
   caption='Perbandingan model pemenang UTS dan pembanding Tugas 10 pada test '
           'set 34 berkas yang sama.')

# ------------------------------------------------------------------ BAB 1
H('BAB 1. INTERPRETASI GLOBAL (SHAP SUMMARY BEESWARM & FEATURE IMPORTANCE)')
P('Interpretasi global dihitung dengan TreeSHAP pada 34 berkas uji. Karena '
  'model dilatih pada matriks hasil pra-pemrosesan, satu fitur kategorikal '
  'diwakili beberapa kolom one-hot. Nilai SHAP dijumlahkan per kolom, lalu '
  'diagregasi per kelompok fitur. Base value model adalah 0,193, yaitu '
  'proporsi kelas positif pada data latar yang dipakai explainer.')
IMG(G / '01_beeswarm.png', 15.8)
CAP('Gambar 1.1 SHAP Beeswarm Plot Decision Tree UTS pada 34 berkas uji. '
    'Setiap titik adalah satu berkas; merah menunjukkan nilai fitur tinggi, '
    'biru nilai rendah.')
IMG(G / '02_mean_shap.png', 15.8)
CAP('Gambar 1.2 Mean |SHAP| Bar Plot: sepuluh fitur dengan kontribusi '
    'rata-rata terbesar.')
IMG(G / '03_grup_shap.png', 13.6)
CAP('Gambar 1.3 Agregasi mean |SHAP| per kelompok fitur. Kelompok beban kerja '
    'bernilai nol karena tidak satu pun fiturnya dipakai pohon.')

P('Tiga gambar di atas memberi kesimpulan yang sama. Model tidak memakai fitur '
  'beban kerja sama sekali. Delapan fitur yang muncul dalam pohon adalah siklus '
  'bulan (bulan_sin, bulan_cos), tiga kategori akta (PPJB, PKR_PT, AJB_Saham), '
  'dan tiga hari masuk (Kamis, Jumat, Senin). Fitur sla_hari, '
  'antrean_berjalan, jumlah_penghadap, dan ada_rups memiliki SHAP nol karena '
  'tidak pernah dipilih sebagai titik pemisah.')
P('Fitur teratas adalah Hari Kamis dengan mean |SHAP| 0,0421. Arahnya negatif: '
  'berkas yang masuk hari Kamis menurunkan probabilitas keterlambatan sekitar '
  '0,04 dibanding rata-rata. Pola ini masuk akal secara operasional karena '
  'Kamis dekat dengan akhir minggu, ketika target penyelesaian dikejar. Namun '
  'hubungan ini asosiatif, bukan kausal.')
P('Akta PPJB berada di peringkat kedua (0,0410) dengan arah positif. Berkas '
  'PPJB menaikkan risiko karena melibatkan pengecekan sertifikat, koordinasi '
  'bank, dan dokumen pihak ketiga. Sebaliknya, berkas bukan PPJB memberi '
  'kontribusi negatif besar, seperti terlihat pada kasus TP dan FN.')
P('Komponen musiman bulan_sin (0,0358) dan bulan_cos (0,0313) menempati '
  'peringkat ketiga dan kelima, keduanya menaikkan risiko pada nilai tinggi. '
  'Model menangkap pola musiman tahunan, misalnya periode padat menjelang tutup '
  'buku. Karena kontinu, arahnya tidak dapat dibaca sebagai bulan tertentu '
  'tanpa melihat kombinasi sin dan cos.')
P('Akta PKR PT (0,0315) juga menaikkan risiko. Kategori ini memiliki volume '
  'terbesar (66 dari 169 berkas) dan umumnya melibatkan beberapa penghadap '
  'serta dokumen pendukung. Dominasi volume membuat PKR PT sering muncul '
  'sebagai pemicu alarm.')
P('Agregasi per kelompok menegaskan ketimpangan: kategori akta 36,5 persen, '
  'hari masuk 35,6 persen, siklus bulan 27,9 persen, dan beban kerja 0 persen. '
  'Tidak ada fitur yang mendominasi di atas 80 persen; kontribusi terbesar '
  'hanya 17,6 persen. Artinya tidak ada kebocoran melalui satu fitur tunggal, '
  'tetapi model sepenuhnya bersandar pada kalender dan jenis akta.')

TABLE([
    ['Rank', 'Nama Fitur', 'Mean |SHAP|', 'Arah Pengaruh Dominan',
     'Makna Domain Bisnis Mitra'],
    ['1', 'Hari: Kamis', '0,0421', 'Aktif menurunkan risiko',
     'Berkas masuk Kamis lebih cepat ditangani karena antrean akhir minggu menipis.'],
    ['2', 'Akta: PPJB', '0,0410', 'Aktif menaikkan risiko',
     'PPJB butuh pengecekan sertifikat dan koordinasi bank.'],
    ['3', 'bulan sin', '0,0358', 'Nilai tinggi menaikkan risiko',
     'Komponen musiman tahunan; periode tertentu lebih padat.'],
    ['4', 'Akta: PKR PT', '0,0315', 'Aktif menaikkan risiko',
     'Perubahan anggaran dasar melibatkan banyak dokumen dan penghadap.'],
    ['5', 'bulan cos', '0,0313', 'Nilai tinggi menaikkan risiko',
     'Komponen musiman yang memuncak di awal/akhir tahun.'],
], lebar=[1.1, 3.4, 2.3, 4.4, 5.8], font=8.5, tengah=(0, 2),
   caption='Lima fitur pendorong terkuat beserta arah dan makna bisnisnya.')

# ------------------------------------------------------------------ BAB 2
H('BAB 2. INTERPRETASI LOKAL & VALIDASI SILANG (SHAP WATERFALL VS LIME)')
P('Tiga kasus dipilih dari 34 berkas uji pada ambang 0,05 yang sama dengan UTS: '
  'satu True Positive (BRK_0167), satu False Negative (BRK_0001), dan satu '
  'False Positive (BRK_0145). Setiap kasus dijelaskan dengan SHAP Waterfall '
  'dan LIME pada indeks identik. LIME memakai 3.000 sampel perturbasi dan '
  'random_state 42.')
IMG(G / 'kasus_TP.png', 16.6)
CAP('Gambar 2.1 True Positive BRK_0167: (A) SHAP Waterfall dan (B) LIME.')
P('Kasus TP BRK_0167 (Keputusan Yayasan, SLA 21 hari, durasi 29 hari, '
  'probabilitas 0,312). Model benar menandai berkas berisiko, tetapi alasannya '
  'bukan durasi yang melewati SLA. SHAP menunjuk bulan_cos (+0,072), bukan Hari '
  'Senin (+0,044), dan bukan Hari Kamis (+0,036). LIME menekankan absennya PPJB '
  '(-0,181) dan AJB Saham (-0,115), serta bukan Hari Kamis (+0,104). Keduanya '
  'sepakat pada peran Hari Kamis, tetapi tidak pada sumber utama. Prediksi benar '
  'untuk alasan yang sebagian salah.')
IMG(G / 'kasus_FN.png', 16.6)
CAP('Gambar 2.2 False Negative BRK_0001: (A) SHAP Waterfall dan (B) LIME.')
P('Kasus FN BRK_0001 (Kuasa, SLA 5 hari, durasi 10 hari, probabilitas 0,045) '
  'adalah kesalahan paling berbahaya. Berkas terlambat 5 hari, tetapi skornya '
  'tepat di bawah ambang. SHAP menunjukkan tiga pendorong negatif: bukan PKR PT '
  '(-0,079), bulan_cos rendah (-0,072), dan bukan AJB Saham (-0,046). LIME '
  'sejalan pada arah: absennya PPJB (-0,195) menurunkan risiko, sedangkan '
  'bulan_sin tinggi (+0,110) dan bukan Hari Kamis (+0,103) menaikkannya, tetapi '
  'tidak cukup melewati ambang. Akar masalahnya: SLA 5 hari tidak pernah '
  'dipakai model.')
IMG(G / 'kasus_FP.png', 16.6)
CAP('Gambar 2.3 False Positive BRK_0145: (A) SHAP Waterfall dan (B) LIME.')
P('Kasus FP BRK_0145 (PPJB, SLA 10 hari, durasi 8 hari, probabilitas 0,600) '
  'adalah alarm palsu paling yakin. Berkas selesai tepat waktu, tetapi model '
  'menandainya berisiko. SHAP menempatkan indikator PPJB sebagai pendorong '
  'dominan (+0,298), diikuti PKR PT (+0,067) dan Hari Kamis (+0,058). LIME '
  'hampir identik: PPJB aktif (+0,194), bukan Hari Kamis (+0,104), dan bukan '
  'AJB Saham (-0,088). Pemicunya label kategori: begitu berkas PPJB, model '
  'menaikkan risiko tanpa memeriksa durasi 8 hari yang masih di bawah SLA 10.')

TABLE([
    ['Kasus Uji (Index)', 'Label Aktual vs Prediksi', 'Top-3 Pendorong SHAP',
     'Top-3 Pendorong LIME', 'Analisis Konsistensi & Akar Kesalahan'],
    ['Kasus 1 (TP) — BRK_0167', 'Aktual 1 | Pred 1 (0,312)',
     'bulan_cos +0,072; bukan Senin +0,044; bukan Kamis +0,036',
     'PPJB=0 −0,181; AJB=0 −0,115; bukan Kamis +0,104',
     'Sebagian konsisten (Hari Kamis). Prediksi benar, alasan utama musiman, '
     'bukan durasi 29 hari vs SLA 21.'],
    ['Kasus 2 (FN) — BRK_0001', 'Aktual 1 | Pred 0 (0,045)',
     'PKR_PT=0 −0,079; bulan_cos −0,072; AJB=0 −0,046',
     'PPJB=0 −0,195; bulan_sin +0,110; bukan Kamis +0,103',
     'Konsisten pada arah kategori. Skor tepat di bawah ambang; SLA 5 hari '
     'tidak dipakai model.'],
    ['Kasus 3 (FP) — BRK_0145', 'Aktual 0 | Pred 1 (0,600)',
     'PPJB +0,298; PKR_PT +0,067; Hari Kamis +0,058',
     'PPJB +0,194; bukan Kamis +0,104; AJB=0 −0,088',
     'Sangat konsisten. Indikator PPJB memicu alarm meski durasi 8 hari masih '
     'di bawah SLA 10.'],
], lebar=[3.0, 3.1, 3.5, 3.5, 3.9], font=8, tengah=(1,),
   caption='Ringkasan tiga kasus lokal dan perbandingan SHAP vs LIME.')

TABLE([
    ['Kasus', 'Daun', 'Sampel di daun', 'Positif / Negatif', 'Probabilitas'],
    ['TP BRK_0167', '7', '16', '5 / 11', '0,3125'],
    ['FN BRK_0001', '5', '22', '1 / 21', '0,0455'],
    ['FP BRK_0145', '9', '5', '3 / 2', '0,6000'],
], lebar=[3.2, 1.8, 3.0, 4.0, 3.0], font=8.5, tengah=(1, 2, 3, 4),
   caption='Daun pohon tempat ketiga kasus berhenti. Probabilitas model adalah '
           'proporsi kelas positif di daun tersebut.')

P('Tabel di atas menjelaskan mengapa probabilitas model kasar. Setiap prediksi '
  'adalah proporsi kelas di satu daun: 5 dari 16, 1 dari 22, dan 3 dari 5. '
  'Ambang 0,05 memotong tepat di antara daun FN (0,0455) dan daun lain, '
  'sehingga perubahan satu berkas dapat menggeser keputusan. Ini konsekuensi '
  'model pohon pada sampel kecil, bukan kelemahan SHAP.')

TABLE([
    ['Kasus', 'Irisan top-5 LIME (3 seed)', 'Kesimpulan'],
    ['TP BRK_0167', '4 dari 5', 'Stabil, satu fitur bergeser'],
    ['FN BRK_0001', '4 dari 5', 'Stabil, satu fitur bergeser'],
    ['FP BRK_0145', '5 dari 5', 'Sangat stabil'],
], lebar=[3.4, 5.2, 7.0], font=8.5, tengah=(1,),
   caption='Stabilitas LIME pada tiga seed (42, 7, 2024). Kesepakatan top-5 '
           'SHAP vs LIME rata-rata 0,518 (Jaccard) pada enam sampel.')

P('LIME cukup stabil: empat dari lima fitur teratas bertahan ketika seed '
  'diubah, dan pada kasus FP kelimanya identik. Namun kesepakatan SHAP dan LIME '
  'secara umum hanya moderat (Jaccard 0,518; rentang 0,25 sampai 0,67 pada enam '
  'sampel). Karena itu laporan ini memakai SHAP sebagai penjelasan utama dan '
  'LIME sebagai pembanding, bukan pengganti.')
SUB('Sintesis Validasi Silang SHAP vs LIME')
P('Pada FP, kedua metode menunjuk PPJB sebagai pendorong utama dengan urutan '
  'sama. Pada FN, keduanya menekankan absennya kategori tertentu, tetapi LIME '
  'memberi bobot lebih besar pada PPJB=0, sedangkan SHAP membagi pengaruh ke '
  'PKR_PT dan komponen musiman. Pada TP, kesepakatan hanya pada Hari Kamis. '
  'Perbedaan ini wajar karena SHAP menghitung kontribusi eksak terhadap '
  'baseline, sedangkan LIME melatih surrogate linear pada perturbasi acak.')
P('Yang lebih penting, kedua metode sama-sama tidak pernah menyebut sla_hari, '
  'antrean_berjalan, atau jumlah_penghadap. Ketidaksepakatan lokal bukan akibat '
  'metode XAI, melainkan karena model memang tidak memakai fitur beban kerja.')

# ------------------------------------------------------------------ BAB 3
H('BAB 3. AUDIT BIAS / LEAKAGE & MATRIKS REKOMENDASI OPERASIONAL MITRA')
SUB('3.1 Audit Leakage')
P('Tidak ditemukan indikasi kebocoran data. Fitur pasca-kejadian seperti '
  'durasi_hari dan tanggal selesai sudah dikeluarkan dari matriks fitur. Tidak '
  'ada fitur ID yang masuk model, dan kontribusi fitur terbesar hanya 17,6 '
  'persen dari total |SHAP|, jauh di bawah ambang bahaya 80 persen. Base value '
  '0,193 konsisten dengan proporsi kelas positif pada data latih.')
SUB('3.2 Audit Bias dan Shortcut Kalender')
P('Meskipun bebas leakage, model menunjukkan bias komposisi yang serius. '
  'Seluruh kontribusi berasal dari kategori akta, hari masuk, dan siklus bulan; '
  'fitur beban kerja nol persen. Model mempelajari "kapan berkas masuk" dan '
  '"akta jenis apa", bukan "seberapa berat pekerjaannya". Ini shortcut '
  'kalender: jalan pintas yang berkorelasi dengan label pada data latih tetapi '
  'tidak menjelaskan sebab keterlambatan.')
P('Bias kedua adalah dominasi kategori. PKR PT mencakup 66 dari 169 berkas dan '
  'menyumbang 12 dari 19 alarm palsu, sedangkan PPJB menjadi pemicu alarm palsu '
  'dengan keyakinan tertinggi (BRK_0145, 0,600). Bias ketiga adalah '
  'ketidakseimbangan kelas: dengan 7 positif pada data uji, satu perubahan '
  'prediksi menggeser recall 14,3 poin persen.')
P('Dampaknya nyata. Pada FN BRK_0001, berkas dengan SLA paling ketat (5 hari) '
  'justru terlewat karena model tidak memakai SLA. Pada FP BRK_0145, berkas '
  'PPJB yang selesai lebih cepat dari SLA tetap ditandai berisiko.')

SUB('3.3 Rincian Kesalahan per Kategori Akta')
baris_err = [['Kategori', 'n', 'TP', 'TN', 'FP', 'FN']]
for r in T['rincian_kategori']:
    baris_err.append([r['kategori'], r['n'], r['tp'], r['tn'], r['fp'], r['fn']])
TABLE(baris_err, lebar=[6.2, 1.8, 1.8, 1.8, 1.8, 1.8], font=8.5,
      tengah=(1, 2, 3, 4, 5),
      caption='Rincian prediksi per kategori akta pada 34 berkas uji.')
P('Tabel ini memperkuat temuan bias. Seluruh tiga berkas PPJB di data uji '
  'menjadi false positive, dan 12 dari 17 berkas PKR PT juga alarm palsu. '
  'Sebaliknya, satu-satunya false negative pada PKR PT dan satu pada Kuasa '
  'menunjukkan kategori berfrekuensi rendah lebih sering terlewat. Model '
  'menghukum kategori besar dan mengabaikan kategori kecil.')

SUB('3.4 Matriks Translasi XAI ke Rekomendasi Operasional')
TABLE([
    ['No', 'Temuan Kuantitatif XAI (SHAP/LIME)',
     'Rekomendasi Kebijakan / Aksi Bisnis Mitra',
     'Rencana Tampilan di Aplikasi UAS'],
    ['1', 'PPJB menaikkan risiko +0,298 pada kasus FP dan menjadi pemicu alarm '
     'palsu tertinggi.',
     'Terapkan ambang khusus per kategori: PPJB 0,25; PKR PT 0,10; kategori '
     'lain 0,05. Uji ulang pada validation sebelum produksi.',
     'Kartu "Alasan Prediksi" menampilkan kategori dan ambang yang berlaku, '
     'dengan warna kuning untuk ambang khusus.'],
    ['2', 'Fitur beban kerja (SLA, antrean, penghadap, RUPS) menyumbang 0% '
     'kontribusi SHAP.',
     'Wajibkan minimal dua fitur beban kerja pada model UAS; tambahkan data '
     'antrean harian dan jam masuk.',
     'Panel "Kualitas Model" menampilkan peringatan bila kontribusi beban '
     'kerja di bawah 10%.'],
    ['3', 'Kasus FN BRK_0001 memiliki SLA 5 hari dan skor 0,045, tepat di '
     'bawah ambang.',
     'Buat aturan override: berkas dengan SLA ≤ 7 hari otomatis masuk daftar '
     'periksa manual, tanpa menunggu skor model.',
     'Badge merah "SLA Pendek — Wajib Cek" pada daftar berkas, terpisah dari '
     'skor model.'],
    ['4', 'Hari Kamis dan siklus bulan mendominasi 63,5% kontribusi, '
     'mengindikasikan shortcut kalender.',
     'Audit bulanan distribusi SHAP; bila porsi kalender tetap > 50%, lakukan '
     'retraining dengan fitur beban kerja dan uji stabilitas antar-bulan.',
     'Dashboard monitoring: tren mean |SHAP| per kelompok fitur dan alert '
     'drift.'],
    ['5', 'LIME dan SHAP sepakat pada PPJB tetapi berbeda pada TP/FN; '
     'ketidakstabilan lokal perlu dijelaskan.',
     'Tampilkan dua lapis penjelasan: ringkasan SHAP (utama) dan catatan LIME '
     '(pembanding), dengan disclaimer indikatif.',
     'Tab "Penjelasan" berisi Top-3 SHAP, tombol "Bandingkan dengan LIME", '
     'dan tautan unduh JSON.'],
], lebar=[1.0, 4.7, 6.2, 5.1], font=8, tengah=(0,),
   caption='Matriks translasi temuan XAI menjadi rekomendasi operasional.')

SUB('3.5 Contoh Payload Penjelasan dan Model Card')
P('Aplikasi UAS akan mengembalikan payload berikut untuk setiap prediksi. '
  'Struktur ini memudahkan Streamlit menampilkan alasan tanpa membuka notebook.')
MONO('''{
  "id_berkas": "BRK_0145",
  "probabilitas": 0.600,
  "ambang": 0.05,
  "keputusan": "Periksa manual",
  "alasan": [
    {"fitur": "Akta: PPJB", "nilai": 1, "kontribusi": 0.298},
    {"fitur": "Akta: PKR PT", "nilai": 0, "kontribusi": 0.067},
    {"fitur": "Hari: Kamis", "nilai": 0, "kontribusi": 0.058}
  ],
  "catatan": "Penjelasan indikatif; keputusan akhir ada pada staf."
}''')
TABLE([
    ['Aspek', 'Isi'],
    ['Tujuan', 'Penyaringan awal berkas berisiko sebelum tenggat'],
    ['Pengguna', 'Staf administrasi dan asisten notaris'],
    ['Data', '169 berkas, 2024-2026, satu kantor'],
    ['Fitur', '25 setelah encoding; beban kerja tidak terpakai'],
    ['Kinerja', 'Macro F1 0,378; ROC-AUC 0,413; PR-AUC 0,190'],
    ['Keterbatasan', 'n kecil, uji 34 berkas, probabilitas kasar per daun'],
    ['Risiko', 'Alarm palsu kategori dominan; shortcut kalender'],
    ['Pemantauan', 'Drift SHAP bulanan; audit ambang per kategori'],
    ['Tata kelola', 'Keputusan akhir manusia; penjelasan wajib ditampilkan'],
], lebar=[3.6, 12.4], font=8.5,
   caption='Model card ringkas untuk tata kelola penggunaan model.')

SUB('3.6 Rencana Integrasi Penjelasan Otomatis')
P('Pada aplikasi UAS, setiap prediksi mengembalikan payload JSON berisi '
  'probabilitas, ambang yang berlaku, dan tiga kontribusi SHAP teratas beserta '
  'arahnya. Streamlit menampilkan kartu "Mengapa berkas ini berisiko?" dengan '
  'urutan alasan, nilai fitur, dan kontribusi dalam poin probabilitas. Untuk '
  'auditor, disediakan tab perbandingan LIME dan tautan unduh penjelasan.')
P('Rencana ini sekaligus menjawab keterbatasan penelitian. Ukuran uji hanya 34 '
  'berkas dan model pohon sangat sederhana; penjelasan SHAP bersifat indikatif, '
  'bukan bukti kausal. Pada Bab IV UAS, model akan dilatih ulang dengan fitur '
  'beban kerja dan ambang per kategori, lalu diuji apakah porsi kalender turun '
  'dan recall pada SLA pendek meningkat.')

# ------------------------------------------------------------------ INTEGRITAS
H('PERNYATAAN INTEGRITAS TIM')
P('Seluruh grafik SHAP, LIME, dan analisis error dalam laporan ini dihasilkan '
  'langsung dari eksekusi notebook kode tim kami pada Test Set bebas leakage '
  'tanpa rekayasa angka.')

# ------------------------------------------------------------------ LAMPIRAN
H('LAMPIRAN: REPRODUKSIBILITAS')
P('Seluruh angka dan grafik dihasilkan oleh xai_notaris.py pada lingkungan '
  'Python 3.12, scikit-learn 1.9.1, SHAP 0.54.1, dan LIME 0.2.0.1. Dataset '
  'memakai hash SHA-256 '
  '686aa269511d6eb26ad661ebfde499ffbfd64383de4e84e93ea54ab23905785b. Split '
  'test, parameter Decision Tree, dan ambang 0,05 identik dengan Proposal UTS.')
B('xai_notaris.py — pelatihan ulang pipeline, TreeSHAP, LIME, dan grafik.')
B('analisis_tambahan.py — agregasi grup, stabilitas LIME, dan rincian error.')
B('Kode_Tugas_11_Kelompok_02.ipynb — notebook reproducible untuk Colab.')
B('hasil/xai.json, hasil/tambahan.json, hasil/mean_shap.csv — angka mentah.')
B('gambar/01_beeswarm.png, 02_mean_shap.png, 03_grup_shap.png, '
  'kasus_TP/FN/FP.png — grafik 300 DPI.')
P('Cara menjalankan: pasang dependensi dari requirements_tugas_11.txt, lalu '
  'jalankan "python xai_notaris.py" dan "python analisis_tambahan.py" dari '
  'folder tugas_11.')

TABLE([
    ['Fitur', 'Arti bisnis'],
    ['sla_hari', 'Tenggat layanan yang dijanjikan untuk jenis akta'],
    ['antrean_berjalan', 'Jumlah berkas terbuka saat berkas baru masuk'],
    ['jumlah_penghadap', 'Banyaknya pihak yang harus hadir dan menandatangani'],
    ['ada_rups', 'RUPS sudah berlangsung saat berkas masuk'],
    ['bulan_sin, bulan_cos', 'Posisi musiman bulan dalam siklus tahunan'],
    ['kategori_akta', 'Jenis layanan akta (14 kategori)'],
    ['hari_masuk', 'Hari kerja berkas diterima'],
    ['durasi_hari', 'Lama penyelesaian; tidak dipakai model (pasca-kejadian)'],
    ['terlambat', 'Label: 1 bila durasi melebihi SLA'],
], lebar=[4.6, 11.4], font=8.5,
   caption='Glosarium fitur untuk pembaca non-teknis.')

for par in DOC.paragraphs:
    t = par.text.strip()
    if len(t) < 90 and (t.startswith('BAB ') or t.startswith('3.')
                        or t.startswith('LAMPIRAN') or t.startswith('PERNYATAAN')
                        or t.startswith('A. ')):
        par.paragraph_format.keep_with_next = True

nomor()
DOC.core_properties.title = ('Tugas 11 - XAI SHAP dan LIME - Kelompok 02 - '
                             'Kantor Notaris & PPAT Aries Buwana')
DOC.core_properties.author = 'Kelompok 02'
DOC.core_properties.subject = 'Explainable AI pada model keterlambatan akta'
DOC.save(str(OUT))
print('DOCX:', OUT)
