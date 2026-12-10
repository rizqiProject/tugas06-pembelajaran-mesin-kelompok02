#!/usr/bin/env python3
"""Laporan Tugas 12 Kelompok 02 — komparasi final, error analysis, jurnal."""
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
TEMPLATE = BASE / 'template_tugas_12.docx'
OUT = BASE / 'Tugas_12_Kelompok_02_NOTARIS_PPAT.docx'
F = json.loads((BASE / 'hasil' / 'final_tabel.json').read_text())
E = json.loads((BASE / 'hasil' / 'error5.json').read_text())
G = BASE / 'gambar'
REPO = 'https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02'
TNR = 'Calibri'

DOC = Document(str(TEMPLATE))
BODY = DOC.element.body
for ch in list(BODY.iterchildren()):
    if ch.tag != qn('w:sectPr'):
        BODY.remove(ch)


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


def H(text, size=13.5, before=12, after=4):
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


def TABLE(data, lebar, caption=None, font=8, tengah=()):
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


def angka(x, n=3):
    return f'{x:.{n}f}'.replace('.', ',')


# ---------------------------------------------------------------- JUDUL
P('UNIVERSITAS NUSA MANDIRI — FAKULTAS TEKNOLOGI INFORMASI (S1)',
  size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('LAPORAN TUGAS MINGGU KE-12: KOMPARASI FINAL VS SOTA, ERROR ANALYSIS, '
  '& TARGET JURNAL SINTA', size=14, bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=2)
P('Pembelajaran Mesin (KG.043.10.A) • Tenggat Mutlak (H-1): HARI KAMIS, '
  '10 DESEMBER 2026, PUKUL 23:59 WIB', size=9.5,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=12)

# ---------------------------------------------------------------- A
H('A. IDENTITAS KELOMPOK & MODEL YANG DIKOMPARASI')
TABLE([
    ['Identitas Kelompok', 'Isian Mahasiswa'],
    ['Kelompok & Kelas', 'Kelompok 02 — 12.8A.12'],
    ['Objek Mitra / Dataset Riset', 'Kantor Notaris & PPAT Aries Buwana, '
     'Jakarta Barat — 169 berkas akta (33 terlambat, 19,5%)'],
    ['Anggota (NIM — Nama)', '1. 12250158 — Muhammad Rizqi Saputra\n'
     '2. 12250162 — Dian Nur Cahya\n3. 12250161 — Dicky Handia'],
    ['Tautan Repositori Final', REPO],
], lebar=[5.2, 11.8], font=9)

P('Laporan ini menutup rangkaian eksperimen sebelum penulisan full paper. '
  'Tiga hal diselesaikan: komparasi lintas semua model yang pernah dilatih '
  '(baseline UTS, model classical terbaik, ensemble, dan Deep Learning Tugas '
  '10), pembedahan lima kesalahan paling kritis dengan bukti SHAP/LIME dari '
  'Tugas 11, serta penguncian dua jurnal SINTA 4 yang gratis sebagai target '
  'publikasi Minggu 13.', before=6)

KOTAK('Ringkasan Eksekutif', [
    'Delapan model dibandingkan pada 34 berkas uji yang sama; tidak ada model '
    'yang melewati ROC-AUC 0,53 — masalah utama ada pada kualitas fitur, bukan '
    'algoritma.',
    'Decision Tree tuned tetap dipilih secara operasional karena recall 0,714 '
    'pada ambang 0,05, meskipun F1-nya 0,378.',
    'Lima kesalahan kritis semuanya dijelaskan oleh kalender dan kategori akta, '
    'bukan oleh SLA atau antrean — bukti shortcut fitur yang sistematis.',
    'Dua jurnal SINTA 4 gratis dikunci: JUTEI (UKDW) sebagai utama dan JTI '
    '(Universitas Teuku Umar) sebagai cadangan, template resmi sudah diunduh.',
])

# ---------------------------------------------------------------- BAB 1
H('BAB 1. TABEL KOMPARASI FINAL LINTAS MODEL (UTS + T10) & SOTA BENCHMARK')
P('Seluruh model dievaluasi pada 34 berkas uji yang sama (7 positif) dengan '
  'split dan seed identik sejak Proposal UTS. Karena pemilihan ambang adalah '
  'bagian dari keputusan operasional, tabel mencantumkan ambang yang dipakai '
  'tiap model. Model baseline dan ensemble memakai ambang default 0,50; '
  'Decision Tree tuned memakai 0,05 hasil OOF F2; MLP memakai ambang validasi '
  'masing-masing (sekitar 0,39). Perbedaan ini disengaja dan dibahas, bukan '
  'disembunyikan.')
P('Waktu inferensi diukur per satu berkas pada CPU yang sama: model-only '
  '(prediksi dari fitur yang sudah ditransformasi) dan end-to-end (termasuk '
  'pembentukan fitur antrean). Nilai model-only dipakai di tabel karena '
  'mengisolasi biaya algoritma; biaya end-to-end dilaporkan di narasi.')

baris = [['Model', 'Kategori', 'Ambang', 'Macro F1', 'ROC-AUC', 'PR-AUC',
          'Waktu (ms)']]
for r in F:
    baris.append([r['model'], r['kategori'],
                  '0,05' if 'tuned' in r['model'] else
                  ('0,39' if 'MLP' in r['model'] else '0,50'),
                  angka(r['macro_f1']), angka(r['roc_auc']),
                  angka(r['pr_auc']), angka(r['latency_ms'], 3)])
TABLE(baris, lebar=[4.7, 2.2, 1.3, 1.6, 1.6, 1.5, 2.1], font=7.5,
      tengah=(2, 3, 4, 5, 6),
      caption='Tabel 1 Komparasi final delapan model pada test set 34 berkas. '
              'Waktu = median 300 prediksi satu berkas (model-only).')

IMG(G / 'perbandingan_final.png', 16.6)
CAP('Gambar 1 (a) Macro F1, ROC-AUC, dan PR-AUC seluruh model; (b) waktu '
    'inferensi model-only dalam skala logaritmik.')

P('Tiga pola menonjol. Pertama, Histogram Gradient Boosting (HGB) memiliki '
  'ROC-AUC tertinggi (0,529) dan PR-AUC 0,233, tetapi pada ambang 0,50 '
  'recall-nya nol sehingga Macro F1 0,433 hanya berasal dari kelas mayoritas. '
  'Ini contoh accuracy paradox yang sama seperti pada UTS: peringkat terbaik '
  'tidak otomatis menjadi keputusan terbaik.')
P('Kedua, Decision Tree default memperoleh Macro F1 tertinggi (0,444) pada '
  'ambang 0,50, tetapi hanya menemukan 1 dari 7 keterlambatan. Decision Tree '
  'tuned sengaja menurunkan ambang ke 0,05 sehingga F1 turun menjadi 0,378, '
  'namun recall naik ke 0,714. Untuk kantor, pertukaran ini disengaja: satu '
  'berkas terlambat yang lolos lebih mahal daripada beberapa pemeriksaan '
  'tambahan. Karena itu model operasional tetap DT tuned, bukan model dengan '
  'F1 tertinggi di ambang default.')
P('Ketiga, Deep Learning tidak unggul. MLP Regularized memperoleh F1 0,339, '
  'ROC-AUC 0,426, dan PR-AUC 0,245. PR-AUC-nya memang lebih tinggi daripada '
  'DT tuned (0,190), tetapi F1 dan recall lebih rendah, dan variasi antar-seed '
  'besar (F1 0,17 sampai 0,62 pada lima seed). Pada 135 baris latih dengan 21 '
  'positif, kapasitas MLP tidak terbayar.')
P('Dari sisi waktu, Decision Tree hanya 0,20 sampai 0,31 ms per berkas; MLP '
  '0,10 sampai 0,19 ms; HGB 1,94 ms; sedangkan Random Forest 34,06 ms karena '
  'mengevaluasi 300 pohon untuk satu prediksi. End-to-end, pembentukan fitur '
  'antrean menambah sekitar 15 sampai 24 ms untuk semua model, sehingga '
  'perbedaan algoritma nyaris tidak terasa pada layanan web. Random Forest '
  'menjadi pilihan terburuk secara komputasi tanpa keunggulan metrik.')

SUB('1.2 Analisis Biaya Kesalahan (Cost-Sensitive)')
P('Karena mitra tidak memakai F1 secara langsung, tabel berikut menerjemahkan '
  'confusion matrix menjadi biaya operasional. Asumsinya eksplisit: satu false '
  'negative (keterlambatan lolos) bernilai 5, 10, atau 20 kali satu false '
  'positive (pemeriksaan tambahan). Angka FN dan FP diambil dari ambang '
  'operasional masing-masing model.')
TABLE([
    ['Model (ambang)', 'FN', 'FP', 'Biaya 5:1', 'Biaya 10:1', 'Biaya 20:1'],
    ['Decision Tree tuned (0,05)', '2', '19', '29', '39', '59'],
    ['MLP Regularized (0,39, rata-rata 5 seed)', '2,4', '18,2', '30,2', '42,2', '66,2'],
    ['Histogram GB (0,50)', '7', '0', '35', '70', '140'],
], lebar=[7.0, 1.6, 1.6, 2.2, 2.2, 2.4], font=8, tengah=(1, 2, 3, 4, 5),
   caption='Tabel 2 Biaya relatif kesalahan pada tiga rasio biaya FN:FP.')
P('Decision Tree tuned menang pada ketiga rasio. Pada rasio 10:1, biayanya 39 '
  'berbanding 42,2 untuk MLP dan 70 untuk HGB. HGB yang tampak unggul pada '
  'ROC-AUC justru paling mahal karena pada ambang 0,50 tidak menandai satu pun '
  'keterlambatan. Ini menegaskan bahwa pemilihan model harus memakai fungsi '
  'biaya mitra, bukan metrik agregat. Analisis sensitivitas ini juga menunjukkan '
  'bahwa kesimpulan tidak bergantung pada satu asumsi biaya.')
P('Keterbatasan analisis: rasio biaya bersifat ilustratif dan belum divalidasi '
  'oleh mitra. Pada Minggu 13, wawancara singkat dengan staf dapat mengganti '
  'rasio ini dengan estimasi jam kerja per pemeriksaan dan dampak satu '
  'keterlambatan.')

SUB('1.1 Perbandingan dengan SOTA Bab II')
P('Tabel 3 membandingkan hasil kami dengan tiga rujukan Bab II. Perbandingan '
  'dilakukan secara kontekstual: dataset, definisi label, dan skala berbeda, '
  'sehingga angka tidak boleh dibandingkan mentah-mentah. Yang dibandingkan '
  'adalah pendekatan metodologis dan besaran relatif.')
TABLE([
    ['Studi SOTA', 'Dataset / Domain', 'Metode', 'Metrik Dilaporkan',
     'Konteks dan Gap terhadap Penelitian Ini'],
    ['Lessmann et al. (2015) [2]', '8 dataset kredit, puluhan ribu baris',
     '41 algoritma, termasuk RF dan boosting', 'AUC 0,75–0,90; ensemble unggul',
     'Data besar dan fitur kaya. AUC kami 0,41–0,53 jauh di bawah karena data '
     '169 baris dan fitur beban kerja tidak terpakai.'],
    ['Saito & Rehmsmeier (2015) [3]', 'Benchmark klasifikasi tidak seimbang',
     'Analisis ROC vs PR', 'PR-AUC lebih informatif pada kelas langka',
     'Kami melaporkan PR-AUC 0,18–0,25 dan menemukan pola yang sama: ROC-AUC '
     'dapat menyesatkan pada 7 positif.'],
    ['Lipton et al. (2014) [6]', 'Optimasi ambang teoretis',
     'Thresholding untuk F1', 'Ambang optimal ≠ 0,50',
     'Kami memakai F2 OOF (0,05) dan membuktikan recall naik dari 0 ke 0,714; '
     'temuan sejalan pada domain biaya asimetris.'],
], lebar=[3.3, 3.3, 3.1, 3.3, 3.5], font=7.5,
   caption='Tabel 3 Perbandingan kontekstual dengan tiga paper SOTA Bab II.')

P('Secara jujur, penelitian ini tidak bersaing pada skor mentah dengan '
  'benchmark kredit. AUC 0,41 sampai 0,53 berarti kemampuan pemeringkatan '
  'lemah, bahkan HGB yang terbaik hanya sedikit di atas tebak acak. '
  'Penyebabnya bukan algoritma, melainkan tiga hal yang terdokumentasi: '
  '(1) hanya 21 contoh positif pada data latih; (2) fitur yang tersedia '
  'didominasi kategori dan kalender, sementara SLA dan antrean tidak pernah '
  'dipakai pohon; (3) label biner menyederhanakan keterlambatan yang di '
  'lapangan bersifat kontinu.')
P('Namun, penelitian ini memberi kontribusi yang tidak ditawarkan benchmark '
  'besar: protokol bebas kebocoran pada data privat satu kantor, kalibrasi '
  'ambang berbasis biaya, dan audit XAI yang menemukan shortcut fitur. '
  'Kontribusi tersebut adalah jenis temuan yang justru sulit diperoleh dari '
  'dataset publik yang sudah bersih. Posisi paper karena itu bukan '
  '"mengalahkan SOTA", melainkan "studi kasus terapan yang jujur dan dapat '
  'direproduksi".')

# ---------------------------------------------------------------- BAB 2
H('BAB 2. ERROR ANALYSIS BERBASIS INSIGHT XAI (T11) & KETERBATASAN')
P('Lima kasus dipilih dari 34 berkas uji: satu True Positive, dua False '
  'Negative, dan dua False Positive. Dua FN dipilih karena keduanya mewakili '
  'kegagalan paling berbahaya; dua FP dipilih dari kategori berbeda (PPJB dan '
  'PKR PT) agar bias kategori terlihat. Setiap kasus memakai indeks yang sama '
  'untuk SHAP Waterfall dan LIME.')

narasi = {
    'TP': 'Kasus TP BRK_0167 (Keputusan Yayasan, SLA 21, durasi 29, p=0,312) '
          'benar ditandai, tetapi pendorongnya bulan_cos (+0,072), bukan Hari '
          'Senin (+0,044), dan bukan Hari Kamis (+0,036). LIME menekankan '
          'absennya PPJB (−0,181) dan AJB Saham (−0,115). Model benar karena '
          'kalender, bukan karena keterlambatan 8 hari di atas SLA.',
    'FN1': 'Kasus FN1 BRK_0001 (Kuasa, SLA 5, durasi 10, p=0,045) terlambat 5 '
           'hari tetapi skornya tepat di bawah ambang. SHAP menunjukkan bukan '
           'PKR PT (−0,079), bulan_cos rendah (−0,072), dan bukan AJB Saham '
           '(−0,046). LIME sejalan: PPJB=0 (−0,195) menurunkan risiko. Fitur '
           'SLA 5 hari, yang paling relevan, tidak dipakai model.',
    'FN2': 'Kasus FN2 BRK_0075 (PKR PT, SLA 14, durasi 18, p=0,000) adalah '
           'kegagalan total. SHAP mencatat Hari Kamis (−0,112) dan bulan_sin '
           '(−0,057) sebagai pendorong negatif; LIME menambahkan PPJB=0 dan '
           'AJB=0. Model sama sekali tidak memiliki jalur untuk melihat bahwa '
           '18 hari melewati SLA 14.',
    'FP1': 'Kasus FP1 BRK_0145 (PPJB, SLA 10, durasi 8, p=0,600) adalah alarm '
           'palsu paling yakin. SHAP menempatkan PPJB (+0,298) sebagai '
           'pendorong dominan, diikuti PKR PT (+0,067) dan Hari Kamis (+0,058); '
           'LIME hampir identik (PPJB +0,194). Begitu berkas berjenis PPJB, '
           'model menaikkan risiko tanpa memeriksa bahwa durasi 8 hari masih di '
           'bawah SLA 10.',
    'FP2': 'Kasus FP2 BRK_0017 (PKR PT, SLA 14, durasi 14, p=0,400) selesai '
           'tepat pada batas SLA. SHAP menunjuk Hari Jumat (+0,096) dan PKR PT '
           '(+0,094); LIME menekankan absennya PPJB dan Hari Kamis. Pola ini '
           'menegaskan bias kategori: PKR PT dan PPJB adalah dua pemicu alarm '
           'palsu utama.',
}
for item in E:
    IMG(G / f"err_{item['label']}.png", 16.4)
    CAP(f"Gambar 2.{E.index(item)+1} Kasus {item['label']} {item['id']}: "
        f"(A) SHAP Waterfall dan (B) LIME.")
    P(narasi[item['label']])

baris = [['No', 'ID / Profil Sampel', 'Aktual vs Prediksi',
          'Pemicu Menurut XAI', 'Implikasi Perbaikan / Keterbatasan']]
for i, item in enumerate(E, 1):
    shap_txt = '; '.join(f'{n} {v:+.2f}'.replace('.', ',')
                         for n, v in item['shap_top3'][:3])
    baris.append([
        str(i), f"{item['id']} — {item['kategori']}, SLA {item['sla']}, "
        f"durasi {item['durasi']}",
        f"Aktual {item['aktual']} | Pred {item['pred']} "
        f"({angka(item['prob'])})",
        shap_txt,
        'Model memakai kalender/kategori, bukan SLA; perlu fitur beban kerja '
        'dan ambang per kategori.'])
TABLE(baris, lebar=[0.8, 4.2, 2.8, 4.6, 4.6], font=7.5, tengah=(0, 2),
      caption='Tabel 4 Ringkasan lima kasus kritis dan akar kesalahannya.')

SUB('2.1 Keterbatasan Model')
B('Ukuran sampel: hanya 34 berkas uji dan 7 positif; satu perubahan prediksi '
  'menggeser recall 14,3 poin persen.')
B('Fitur: SLA, antrean, jumlah penghadap, dan RUPS memiliki kontribusi SHAP '
  'nol; model tidak memiliki jalur untuk memakai beban kerja.')
B('Probabilitas kasar: prediksi adalah proporsi kelas di daun (misalnya 1/22 '
  'atau 3/5), sehingga ambang 0,05 rapuh.')
B('Label biner: keterlambatan 1 hari dan 30 hari diperlakukan sama; tidak ada '
  'informasi besaran keterlambatan.')
B('XAI pada fitur hasil encoding: satu kategori terpecah menjadi beberapa '
  'kolom, sehingga interpretasi perlu agregasi.')
B('LIME stokastik: top-5 bergeser 0 sampai 1 fitur antar-seed; SHAP tetap '
  'menjadi acuan utama.')

P('Pola yang muncul bukan acak. Kelima kasus, baik yang benar maupun salah, '
  'dijelaskan oleh kalender dan kategori; tidak satu pun oleh SLA atau '
  'antrean. Ini berarti error analysis bukan sekadar daftar kesalahan, '
  'melainkan bukti sistematis bahwa desain fitur perlu diubah sebelum model '
  'dipertajam. Implikasi ini akan menjadi tulang punggung bagian Discussion '
  'dan Limitations pada full paper.')

# ---------------------------------------------------------------- BAB 3
H('BAB 3. REKOMENDASI OPERASIONAL MITRA & PENGUNCIAN TARGET JURNAL SINTA')
P('Rekomendasi disusun dari temuan kuantitatif, bukan dari intuisi. Setiap '
  'rekomendasi memiliki pemilik, indikator keberhasilan, dan kaitannya dengan '
  'fitur SHAP.')
TABLE([
    ['No', 'Temuan Kuantitatif', 'Rekomendasi Operasional',
     'Indikator Keberhasilan', 'Penanggung Jawab'],
    ['1', 'PPJB +0,298 dan PKR PT +0,094 menjadi pemicu alarm palsu utama.',
     'Ambang per kategori: PPJB 0,25; PKR PT 0,10; lainnya 0,05; uji pada '
     'validation sebelum produksi.',
     'Alarm palsu turun ≥30% tanpa menurunkan recall >5 poin.',
     'Asisten Notaris (QC)'],
    ['2', 'Fitur beban kerja menyumbang 0% kontribusi SHAP.',
     'Wajibkan minimal dua fitur beban kerja (SLA, antrean, jam masuk) pada '
     'model UAS; tambahkan pencatatan antrean harian.',
     'Kontribusi beban kerja ≥20% pada SHAP; AUC naik ≥0,05.',
     'Koordinator data & tim ML'],
    ['3', 'FN BRK_0001 (SLA 5) dan FN2 BRK_0075 (SLA 14) terlewat karena SLA '
     'tidak dipakai.',
     'Aturan override: SLA ≤ 7 hari otomatis masuk daftar periksa manual; '
     'SLA 8–14 hari mendapat prioritas kedua.',
     'Zero missed untuk SLA ≤ 7 hari pada tiga bulan pertama.',
     'Staf administrasi'],
    ['4', 'Kalender (hari + bulan) menyumbang 63,5% kontribusi.',
     'Audit drift SHAP bulanan; bila porsi kalender >50%, retraining dengan '
     'fitur beban kerja dan uji stabilitas antar-bulan.',
     'Porsi kalender <50%; tidak ada penurunan F1 >0,03 antar-bulan.',
     'Tim ML & auditor internal'],
    ['5', 'Probabilitas kasar per daun dan ambang 0,05 rapuh.',
     'Tampilkan penjelasan top-3 SHAP dan confidence interval di dashboard; '
     'sertakan disclaimer bahwa skor bukan keputusan final.',
     '100% prediksi memiliki penjelasan; keluhan pengguna <5%.',
     'Tim produk & Notaris'],
], lebar=[0.8, 3.8, 5.2, 4.2, 3.0], font=7.5, tengah=(0,),
   caption='Tabel 5 Lima rekomendasi operasional berbasis temuan XAI.')

SUB('3.1 Target Jurnal SINTA 3–5 (Gratis)')
P('Dua jurnal dikunci setelah memeriksa status akreditasi, biaya, ruang '
  'lingkup, dan ketersediaan template resmi. Keduanya SINTA 4 dan tidak '
  'memungut biaya submission maupun publikasi. Template .docx sudah diunduh '
  'dan disimpan di repositori sebagai bukti.')
TABLE([
    ['Prioritas', 'Nama Jurnal & Penerbit', 'Peringkat SINTA', 'URL OJS Resmi',
     'Biaya Publikasi', 'Status Template OJS'],
    ['Pilihan Utama', 'JUTEI — Jurnal Terapan Teknologi Informasi, '
     'Universitas Kristen Duta Wacana', 'SINTA 4 (SK 355/DST/D.D1/HM.01.01/'
     '2026; berlaku 2024–2028)', 'https://jutei.ukdw.ac.id',
     'Gratis / Rp 0 (tanpa APC)',
     'Sudah diunduh: Template_JUTEI.docx (937 KB; SHA-256 06ace5c4…)'],
    ['Pilihan Cadangan', 'JTI — Jurnal Teknologi Informasi, Universitas Teuku '
     'Umar', 'SINTA 4 (profil SINTA 13986)', 'https://journal.utu.ac.id/'
     'index.php/jti', 'Gratis / Rp 0 (tanpa APC)',
     'Sudah diunduh: Template_JTI_UTU.docx (103 KB; SHA-256 6275caae…)'],
], lebar=[1.8, 3.9, 3.0, 2.8, 2.3, 3.2], font=7.5,
   caption='Tabel 6 Dua target jurnal SINTA 4 gratis beserta bukti template.')

P('JUTEI dipilih sebagai utama karena ruang lingkupnya mencakup kecerdasan '
  'artificial, data mining, dan sistem pendukung keputusan; terbit dua kali '
  'setahun (April dan Oktober) dengan batas naskah 1 Februari dan 1 Agustus; '
  'terindeks DOAJ dan Crossref; serta tidak memungut biaya. JTI menjadi '
  'cadangan karena juga SINTA 4, gratis, dan memiliki DOI 10.35308, dengan '
  'jadwal Mei dan Oktober. Keduanya memberi jalur publikasi tanpa biaya yang '
  'realistis untuk mahasiswa.')
P('Rencana Minggu 13: menulis full paper 8–10 halaman di template JUTEI, '
  'memindahkan Tabel 1–6 dan Gambar 1–2 ke bagian Results, lalu submit paling '
  'lambat awal Januari 2027 agar masuk edisi April. Jika ditolak, naskah '
  'disesuaikan ke template JTI dan dikirim sebelum edisi Mei. Risiko yang '
  'dihindari: jurnal predator, biaya tersembunyi, dan klaim SOTA yang tidak '
  'terbukti.')

SUB('3.2 Rancangan Kesimpulan untuk Full Paper')
P('Kesimpulan paper akan menyatakan bahwa pada data administrasi notaris yang '
  'kecil dan tidak seimbang, model pohon yang dipangkas dan dikalibrasi tetap '
  'lebih berguna secara operasional daripada Deep Learning. Decision Tree '
  'tuned mencapai recall 0,714 pada ambang 0,05, sedangkan MLP regularized '
  'berhenti pada 0,657 dengan variasi antar-seed yang besar. Keunggulan '
  'klasik di sini bersifat praktis, bukan absolut.')
P('Kontribusi utama bukan skor, melainkan bukti bahwa audit XAI dapat '
  'mengungkap shortcut fitur: kelima kesalahan kritis dijelaskan oleh kalender '
  'dan kategori, sementara SLA dan antrean tidak pernah dipakai. Temuan ini '
  'mengubah arah pengembangan dari "mencari algoritma yang lebih rumit" '
  'menjadi "memperbaiki desain fitur dan tata kelola ambang".')
P('Keterbatasan dinyatakan terbuka: 34 berkas uji, 7 positif, label biner, '
  'satu kantor, dan probabilitas kasar per daun. Pekerjaan lanjutan mencakup '
  'penambahan fitur beban kerja, ambang per kategori, validasi lintas kantor, '
  'serta pemantauan drift SHAP sebelum model dipakai rutin.')

# ---------------------------------------------------------------- INTEGRITAS
SUB('3.3 Klaim yang Diajukan dan yang Tidak Diajukan')
P('Agar paper tidak overclaim, batas kontribusi ditetapkan sejak awal.')
B('Diklaim: protokol bebas kebocoran pada data privat satu kantor dapat '
  'direproduksi dan diaudit.')
B('Diklaim: kalibrasi ambang berbasis biaya mengubah recall dari 0 menjadi '
  '0,714 pada model yang sama.')
B('Diklaim: audit SHAP/LIME menemukan shortcut kalender yang tidak terlihat '
  'dari metrik agregat.')
B('Tidak diklaim: model ini mengungguli SOTA, dapat digeneralisasi ke kantor '
  'lain, atau siap menggantikan keputusan Notaris/PPAT.')
B('Tidak diklaim: hubungan kausal antara fitur dan keterlambatan; seluruh '
  'interpretasi bersifat asosiatif.')

H('PERNYATAAN INTEGRITAS TIM')
P('Seluruh angka komparasi, grafik, analisis error, dan tautan jurnal pada '
  'laporan ini dihasilkan dari eksekusi kode tim sendiri. Tidak ada angka yang '
  'direkayasa, dan perbandingan dengan SOTA disajikan secara kontekstual tanpa '
  'klaim keunggulan yang tidak terbukti.')

# ---------------------------------------------------------------- LAMPIRAN
H('LAMPIRAN: REPRODUKSIBILITAS & BUKTI JURNAL')
P('Dataset memakai hash SHA-256 '
  '686aa269511d6eb26ad661ebfde499ffbfd64383de4e84e93ea54ab23905785b. Split '
  'test, hyperparameter Decision Tree, dan ambang 0,05 identik dengan Proposal '
  'UTS. Waktu inferensi diukur pada CPU yang sama dengan 300 ulangan per '
  'model.')
B('analisis_final.py — komparasi delapan model dan pengukuran latensi.')
B('analisis_error5.py — lima kasus kritis, SHAP Waterfall, dan LIME.')
B('susun_tabel.py — konsolidasi metrik resmi dan grafik perbandingan.')
B('jurnal/Template_JUTEI.docx dan jurnal/Template_JTI_UTU.docx — template '
  'resmi yang sudah diunduh (bukti pada Tabel 6).')
B('hasil/final_tabel.json, hasil/error5.json — angka mentah laporan.')
P('Cara menjalankan: pasang dependensi dari requirements_tugas_12.txt, lalu '
  'jalankan "python analisis_final.py", "python analisis_error5.py", dan '
  '"python susun_tabel.py" dari folder tugas_12.')

nomor()
DOC.core_properties.title = ('Tugas 12 - Komparasi Final, Error Analysis, dan '
                             'Target Jurnal SINTA - Kelompok 02')
DOC.core_properties.author = 'Kelompok 02'
DOC.core_properties.subject = ('Komparasi model, error analysis XAI, dan target '
                               'jurnal SINTA 4')
DOC.save(str(OUT))
print('DOCX:', OUT)
