#!/usr/bin/env python3
"""Menyusun Laporan Tugas 11 (XAI) Kelompok 02 dari template resmi."""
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
G = BASE / 'gambar'
REPO = 'https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02'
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
            fmt(p, b[1], bold=(jenis == 'h'),
                indent=(0 if jenis == 'h' else 1.0),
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
        fmt(anchor, blok[0][1], bold=(jenis == 'h'),
            indent=(0 if jenis == 'h' else 1.0),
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


def kunci():
    for t in DOC.tables:
        prev = t._tbl.getprevious()
        if prev is not None and prev.tag == qn('w:p'):
            Paragraph(prev, DOC).paragraph_format.keep_with_next = True
        for i, row in enumerate(t.rows):
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            if i < len(t.rows) - 1:
                for sel in row.cells:
                    for par in sel.paragraphs:
                        par.paragraph_format.keep_with_next = True
    for par in DOC.paragraphs:
        if par.style.name.startswith('Heading'):
            par.paragraph_format.keep_with_next = True
        if par._p.findall('.//' + qn('w:drawing')):
            par.paragraph_format.keep_with_next = True


def nomor():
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
T0, T1, T2, T3 = DOC.tables

# ---------------------------------------------------------------- A
isi(T0, [
    ['Parameter', 'Isian Kelompok'],
    ['Kelompok / Kelas', 'Kelompok 02 — 12.8A.12'],
    ['Nama Anggota & NIM', '1. Muhammad Rizqi Saputra (12250158)\n'
     '2. Dian Nur Cahya (12250162)\n3. Dicky Handia (12250161)'],
    ['Objek Riset Mitra & Dataset', 'Kantor Notaris & PPAT Aries Buwana — '
     '169 berkas akta, 25 fitur setelah encoding (14 kategori akta, 5 hari, '
     '6 numerik)'],
    ['Model Pemenang (UTS vs T10)', 'Decision Tree tuned (UTS/Tugas 06): '
     'Macro F1 0,378; ROC-AUC 0,413; PR-AUC 0,190; ambang 0,05. '
     'Mengungguli MLP Tugas 10 (Macro F1 0,339).'],
    ['Metode XAI yang Diterapkan', 'TreeSHAP (global dan lokal) + LIME '
     'Tabular (validasi silang lokal)'],
    ['Tautan Notebook Reproducible', REPO + '/blob/main/tugas_11/'
     'Kode_Tugas_11_Kelompok_02.ipynb'],
], lebar=[5.2, 11.8], font=9)

p2 = Paragraph(T0._tbl.getnext(), DOC)
fmt(p2, 'Laporan ini membongkar mekanisme keputusan model pemenang, yaitu '
        'Decision Tree hasil Optuna yang menjadi model terbaik pada Proposal '
        'UTS. Fokus analisis bukan mengejar skor baru, melainkan memeriksa '
        'apakah alasan di balik prediksi masuk akal secara bisnis, di mana '
        'model keliru, dan apakah ada indikasi bias atau kebocoran data.')

# ---------------------------------------------------------------- BAB 1
p = cari('[Tempelkan Gambar 1.1')
ganti(p, [
    ('p', 'Interpretasi global dihitung dengan TreeSHAP pada 34 berkas uji. '
          'Karena model dilatih pada matriks hasil pra-pemrosesan, satu fitur '
          'kategorikal diwakili beberapa kolom one-hot. Nilai SHAP dijumlahkan '
          'per kolom, lalu diagregasi per kelompok fitur pada bagian akhir. '
          'Base value model adalah 0,193, yaitu rata-rata probabilitas '
          'keterlambatan pada data latar yang dipakai explainer.'),
    ('img', G / '01_beeswarm.png', 15.8),
    ('cap', 'Gambar 1.1 SHAP Beeswarm Plot Decision Tree UTS pada 34 berkas '
            'uji. Setiap titik adalah satu berkas; warna merah menunjukkan '
            'nilai fitur tinggi dan biru nilai rendah.'),
    ('img', G / '02_mean_shap.png', 15.8),
    ('cap', 'Gambar 1.2 Mean |SHAP| Bar Plot: sepuluh fitur dengan kontribusi '
            'rata-rata terbesar terhadap prediksi.'),
    ('p', 'Gambar 1.1 dan 1.2 menunjukkan pola yang konsisten: model tidak '
          'memakai fitur beban kerja sama sekali. Delapan fitur yang muncul '
          'dalam pohon adalah siklus bulan (bulan_sin, bulan_cos), tiga '
          'kategori akta (PPJB, PKR_PT, AJB_Saham), dan tiga hari masuk '
          '(Kamis, Jumat, Senin). Fitur sla_hari, antrean_berjalan, '
          'jumlah_penghadap, dan ada_rups memiliki nilai SHAP nol karena tidak '
          'pernah dipilih sebagai titik pemisah. Temuan ini menjadi benang '
          'merah seluruh laporan.'),
])

t1 = T1
baris = [['Rank', 'Nama Fitur', 'Mean |SHAP|', 'Arah Pengaruh Dominan',
          'Makna Domain Bisnis Mitra']]
makna = {
    'Hari: Kamis': 'Berkas yang masuk hari Kamis cenderung lebih cepat '
                   'ditangani karena antrean menjelang akhir minggu menipis.',
    'Akta: PPJB': 'PPJB memerlukan pengecekan sertifikat dan koordinasi bank, '
                  'sehingga risiko keterlambatan lebih tinggi.',
    'bulan sin': 'Komponen musiman siklus tahunan; periode tertentu memiliki '
                 'beban akta lebih padat.',
    'Akta: PKR PT': 'Perubahan anggaran dasar melibatkan beberapa dokumen dan '
                    'penghadap, sehingga rawan tertunda.',
    'bulan cos': 'Komponen musiman yang memuncak di awal/akhir tahun, saat '
                 'banyak transaksi tutup buku.',
}
for t in X['top_fitur'][:5]:
    baris.append([t['rank'], t['fitur'],
                  f"{t['mean_abs_shap']:.4f}".replace('.', ','),
                  t['arah'], makna.get(t['fitur'], '-')])
isi(t1, baris, lebar=[1.1, 3.6, 2.3, 4.4, 5.6], font=8.5, tengah=(0, 2))

sisip(cari('Gambar 1.1 dan 1.2 menunjukkan'), [
    ('p', 'Fitur teratas adalah Hari Kamis dengan mean |SHAP| 0,0421. Arah '
          'pengaruhnya negatif: ketika berkas masuk hari Kamis, kontribusinya '
          'menurunkan probabilitas keterlambatan sekitar 0,04 dibandingkan '
          'rata-rata. Pola ini masuk akal secara operasional karena Kamis '
          'berada dekat akhir minggu, ketika target penyelesaian mingguan '
          'biasanya dikejar. Namun, hubungan ini bersifat asosiatif, bukan '
          'kausal; model tidak mengetahui beban kerja sebenarnya.'),
    ('p', 'Akta PPJB berada di peringkat kedua (0,0410) dengan arah positif. '
          'Jika sebuah berkas berkategori PPJB, kontribusinya menaikkan risiko. '
          'PPJB memang melibatkan pengecekan sertifikat, koordinasi bank, dan '
          'sering menunggu dokumen pihak ketiga, sehingga wajar bila menjadi '
          'sinyal risiko. Sebaliknya, berkas bukan PPJB memberi kontribusi '
          'negatif yang cukup besar, seperti terlihat pada kasus TP dan FN di '
          'Bab 2.'),
    ('p', 'Komponen musiman bulan_sin (0,0358) dan bulan_cos (0,0313) menempati '
          'peringkat ketiga dan kelima. Nilai tinggi pada kedua komponen '
          'menaikkan risiko, yang menunjukkan model menangkap pola musiman '
          'tahunan, misalnya periode padat menjelang tutup buku. Karena '
          'komponen ini kontinu, arahnya tidak dapat dibaca sebagai "bulan '
          'tertentu" tanpa melihat kombinasi sin dan cos.'),
    ('p', 'Akta PKR PT (0,0315) juga menaikkan risiko. Kategori ini memiliki '
          'volume terbesar (66 dari 169 berkas) dan umumnya melibatkan '
          'beberapa penghadap serta dokumen pendukung. Dominasi volume membuat '
          'PKR PT sering muncul sebagai pemicu alarm, termasuk pada alarm palsu '
          'yang dibahas di Bab 2.'),
    ('p', 'Agregasi per kelompok memberi gambaran yang lebih tegas: kategori '
          'akta menyumbang 36,5 persen total |SHAP|, hari masuk 35,6 persen, '
          'siklus bulan 27,9 persen, dan beban kerja 0 persen. Tidak ada satu '
          'fitur yang mendominasi di atas 80 persen; kontribusi terbesar hanya '
          '17,6 persen. Artinya, tidak ada indikasi kebocoran data melalui satu '
          'fitur tunggal, tetapi ada ketimpangan besar: model sepenuhnya '
          'bersandar pada kalender dan jenis akta, bukan pada SLA atau antrean.'),
])

# ---------------------------------------------------------------- BAB 2
p = cari('[Bedah minimal 3 sampel spesifik')
ganti(p, [
    ('p', 'Tiga kasus dipilih dari 34 berkas uji pada ambang 0,05 yang sama '
          'dengan UTS: satu True Positive (BRK_0167), satu False Negative '
          '(BRK_0001), dan satu False Positive (BRK_0145). Setiap kasus '
          'dijelaskan dengan SHAP Waterfall dan LIME pada indeks yang identik. '
          'LIME dijalankan dengan 3.000 sampel perturbasi dan random_state 42 '
          'agar hasil dapat direproduksi.'),
    ('img', G / 'kasus_TP.png', 16.6),
    ('cap', 'Gambar 2.1 Kasus True Positive BRK_0167: (A) SHAP Waterfall dan '
            '(B) LIME pada sampel yang sama.'),
    ('p', 'Kasus TP BRK_0167 (Keputusan Yayasan, SLA 21 hari, durasi 29 hari, '
          'probabilitas 0,312). Model benar menandai berkas ini sebagai '
          'berisiko. Namun, alasan yang dipakai bukan durasi yang melewati SLA, '
          'melainkan komponen musiman bulan_cos (+0,072), Hari Senin (+0,044), '
          'dan Hari Kamis (+0,036). LIME memberi penekanan berbeda: absennya '
          'PPJB (-0,181) dan AJB Saham (-0,115) menurunkan risiko, sedangkan '
          'bukan Hari Kamis (+0,104) menaikkannya. Kedua metode sepakat pada '
          'peran Hari Kamis, tetapi tidak pada sumber utama. Kesimpulannya, '
          'prediksi benar untuk alasan yang sebagian salah: model menangkap '
          'pola kalender, bukan keterlambatan 8 hari di atas SLA.'),
    ('img', G / 'kasus_FN.png', 16.6),
    ('cap', 'Gambar 2.2 Kasus False Negative BRK_0001: (A) SHAP Waterfall dan '
            '(B) LIME pada sampel yang sama.'),
    ('p', 'Kasus FN BRK_0001 (Kuasa, SLA 5 hari, durasi 10 hari, probabilitas '
          '0,045) adalah kesalahan paling berbahaya. Berkas terlambat 5 hari, '
          'tetapi skornya hanya 0,045, tepat di bawah ambang 0,05. SHAP '
          'menunjukkan tiga pendorong negatif: bukan PKR PT (-0,079), '
          'bulan_cos rendah (-0,072), dan bukan AJB Saham (-0,046). LIME '
          'sejalan pada arah: absennya PPJB (-0,195) menurunkan risiko, '
          'sedangkan bulan_sin tinggi (+0,110) dan bukan Hari Kamis (+0,103) '
          'menaikkannya, tetapi tidak cukup untuk melewati ambang. Akar '
          'masalahnya jelas: SLA 5 hari, fitur yang paling relevan secara '
          'domain, tidak pernah dipakai model.'),
    ('img', G / 'kasus_FP.png', 16.6),
    ('cap', 'Gambar 2.3 Kasus False Positive BRK_0145: (A) SHAP Waterfall dan '
            '(B) LIME pada sampel yang sama.'),
    ('p', 'Kasus FP BRK_0145 (PPJB, SLA 10 hari, durasi 8 hari, probabilitas '
          '0,600) adalah alarm palsu dengan keyakinan tertinggi. Berkas selesai '
          'tepat waktu, tetapi model menandainya berisiko. SHAP menempatkan '
          'indikator PPJB sebagai pendorong dominan (+0,298), diikuti PKR PT '
          '(+0,067) dan Hari Kamis (+0,058). LIME hampir identik: PPJB aktif '
          '(+0,194), bukan Hari Kamis (+0,104), dan bukan AJB Saham (-0,088). '
          'Di sini SHAP dan LIME paling selaras. Pemicunya adalah label '
          'kategori: begitu berkas berjenis PPJB, model menaikkan risiko tanpa '
          'memeriksa bahwa durasi 8 hari masih di bawah SLA 10 hari.'),
])

isi(T2, [
    ['Kasus Uji (Index)', 'Label Aktual vs Prediksi', 'Top-3 Pendorong SHAP',
     'Top-3 Pendorong LIME', 'Analisis Konsistensi & Akar Kesalahan'],
    ['Kasus 1 (TP) — BRK_0167', 'Aktual 1 | Pred 1 (0,312)',
     'bulan_cos +0,072; Hari Senin +0,044; Hari Kamis +0,036',
     'PPJB=0 −0,181; AJB=0 −0,115; bukan Kamis +0,104',
     'Sebagian konsisten (Hari Kamis). Prediksi benar, tetapi alasan utama '
     'musiman, bukan durasi 29 hari vs SLA 21.'],
    ['Kasus 2 (FN) — BRK_0001', 'Aktual 1 | Pred 0 (0,045)',
     'PKR_PT=0 −0,079; bulan_cos −0,072; AJB=0 −0,046',
     'PPJB=0 −0,195; bulan_sin +0,110; bukan Kamis +0,103',
     'Konsisten pada arah kategori. Skor tepat di bawah ambang; SLA 5 hari '
     'tidak dipakai model sehingga keterlambatan 5 hari terlewat.'],
    ['Kasus 3 (FP) — BRK_0145', 'Aktual 0 | Pred 1 (0,600)',
     'PPJB +0,298; PKR_PT +0,067; Hari Kamis +0,058',
     'PPJB +0,194; bukan Kamis +0,104; AJB=0 −0,088',
     'Sangat konsisten. Indikator PPJB memicu alarm meski durasi 8 hari masih '
     'di bawah SLA 10 hari.'],
], lebar=[3.0, 3.1, 3.5, 3.5, 3.9], font=8, tengah=(1,))

sisip(Paragraph(T2._tbl.getnext(), DOC), [
    ('h', 'Sintesis Validasi Silang SHAP vs LIME'),
    ('p', 'Dari tiga kasus, tingkat keselarasan berbeda. Pada FP, kedua metode '
          'menunjuk PPJB sebagai pendorong utama dengan urutan yang sama. Pada '
          'FN, keduanya menekankan absennya kategori tertentu, tetapi LIME '
          'memberi bobot lebih besar pada PPJB=0, sedangkan SHAP membagi '
          'pengaruh ke PKR_PT dan komponen musiman. Pada TP, kesepakatan hanya '
          'terjadi pada Hari Kamis; sumber utama berbeda. Perbedaan ini wajar '
          'karena SHAP menghitung kontribusi eksak terhadap baseline model, '
          'sedangkan LIME melatih surrogate linear pada sampel perturbasi yang '
          'acak.'),
    ('p', 'Yang lebih penting, kedua metode sama-sama tidak pernah menyebut '
          'sla_hari, antrean_berjalan, atau jumlah_penghadap. Artinya, '
          'ketidaksepakatan lokal bukan akibat metode XAI, melainkan karena '
          'model memang tidak memakai fitur beban kerja. Validasi silang ini '
          'menguatkan temuan audit: masalah utama ada pada pemilihan fitur oleh '
          'model, bukan pada cara menjelaskannya.'),
])

# ---------------------------------------------------------------- BAB 3
p = cari('[Uraikan hasil pemeriksaan ada/tidaknya indikasi bias')
ganti(p, [
    ('h', '3.1 Audit Leakage'),
    ('p', 'Tidak ditemukan indikasi kebocoran data. Fitur pasca-kejadian '
          'seperti durasi_hari dan tanggal_selesai sudah dikeluarkan dari '
          'matriks fitur. Tidak ada fitur ID yang masuk model, dan kontribusi '
          'fitur terbesar hanya 17,6 persen dari total |SHAP|, jauh di bawah '
          'ambang bahaya 80 persen. Base value 0,193 juga konsisten dengan '
          'proporsi kelas positif pada data latih, sehingga tidak ada sinyal '
          'bahwa model melihat label secara tidak langsung.'),
    ('h', '3.2 Audit Bias dan Shortcut Kalender'),
    ('p', 'Meskipun bebas leakage, model menunjukkan bias komposisi yang '
          'serius. Seluruh kontribusi berasal dari kategori akta, hari masuk, '
          'dan siklus bulan; fitur beban kerja menyumbang nol persen. Model '
          'dengan demikian mempelajari "kapan berkas masuk" dan "akta jenis '
          'apa", bukan "seberapa berat pekerjaannya". Ini adalah shortcut '
          'kalender, yaitu jalan pintas yang berkorelasi dengan label pada '
          'data latih tetapi tidak menjelaskan sebab keterlambatan.'),
    ('p', 'Bias kedua adalah dominasi kategori. PKR PT mencakup 66 dari 169 '
          'berkas dan menyumbang 12 dari 19 alarm palsu, sedangkan PPJB '
          'menjadi pemicu alarm palsu dengan keyakinan tertinggi (BRK_0145, '
          '0,600). Model cenderung menghukum kategori berfrekuensi tinggi tanpa '
          'memeriksa SLA masing-masing berkas. Bias ketiga adalah ketidakseimbangan '
          'kelas: dengan 7 positif pada data uji, satu perubahan prediksi '
          'menggeser recall 14,3 poin persen, sehingga ambang 0,05 sangat '
          'rentan.'),
    ('p', 'Dampak praktisnya nyata. Pada kasus FN BRK_0001, berkas dengan SLA '
          'paling ketat (5 hari) justru terlewat karena model tidak memakai '
          'SLA. Pada kasus FP BRK_0145, berkas PPJB yang selesai lebih cepat '
          'dari SLA tetap ditandai berisiko. Keduanya menunjukkan bahwa '
          'penjelasan XAI bukan sekadar pelengkap, melainkan alat audit yang '
          'menemukan cacat desain fitur.'),
    ('h', '3.3 Matriks Translasi XAI ke Rekomendasi Operasional'),
])

isi(T3, [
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
     'antrean harian dan jam masuk. Gunakan seleksi fitur yang memaksa '
     'kelompok beban kerja dipertimbangkan.',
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
     'Audit bulanan distribusi SHAP; bila porsi kalender tetap > 50%, '
     'lakukan retraining dengan fitur beban kerja dan uji stabilitas '
     'antar-bulan.',
     'Dashboard monitoring: grafik tren mean |SHAP| per kelompok fitur dan '
     'alert drift.'],
    ['5', 'LIME dan SHAP sepakat pada PPJB tetapi berbeda pada TP/FN; '
     'ketidakstabilan lokal perlu dijelaskan ke pengguna.',
     'Tampilkan dua lapis penjelasan: ringkasan SHAP (utama) dan catatan '
     'LIME (pembanding), dengan disclaimer bahwa penjelasan bersifat '
     'indikatif.',
     'Tab "Penjelasan" berisi Top-3 SHAP, tombol "Bandingkan dengan LIME", '
     'dan tautan unduh JSON penjelasan.'],
], lebar=[1.0, 4.7, 6.2, 5.1], font=8, tengah=(0,))

sisip(Paragraph(T3._tbl.getnext(), DOC), [
    ('h', '3.4 Rencana Integrasi Penjelasan Otomatis'),
    ('p', 'Pada aplikasi UAS, setiap prediksi akan mengembalikan payload JSON '
          'berisi probabilitas, ambang yang berlaku, dan tiga kontribusi SHAP '
          'teratas beserta arahnya. Streamlit menampilkan kartu "Mengapa '
          'berkas ini berisiko?" dengan urutan alasan, nilai fitur, dan '
          'kontribusi dalam poin probabilitas. Untuk auditor, disediakan tab '
          'terpisah yang menampilkan perbandingan LIME dan tautan unduh '
          'penjelasan, sehingga keputusan dapat ditelusuri tanpa membuka '
          'notebook.'),
    ('p', 'Rencana ini sekaligus menjawab keterbatasan penelitian. Ukuran data '
          'uji hanya 34 berkas dan model pohon sangat sederhana; penjelasan '
          'SHAP karena itu bersifat indikatif, bukan bukti kausal. Pada Bab IV '
          'UAS, model akan dilatih ulang dengan fitur beban kerja dan ambang '
          'per kategori, lalu diuji apakah porsi kalender turun dan recall '
          'pada SLA pendek meningkat.'),
])

# ---------------------------------------------------------------- integritas & lampiran
p = cari('Seluruh grafik SHAP, LIME')
fmt(p, p.text, indent=1.0, line=1.2)

sisip(p, [
    ('h', 'LAMPIRAN: REPRODUKSIBILITAS'),
    ('p', 'Seluruh angka dan grafik dihasilkan oleh xai_notaris.py pada '
          'lingkungan Python 3.12, scikit-learn 1.9.1, SHAP 0.54.1, dan LIME '
          '0.2.0.1. Dataset memakai hash SHA-256 '
          '686aa269511d6eb26ad661ebfde499ffbfd64383de4e84e93ea54ab23905785b. '
          'Split test, parameter Decision Tree, dan ambang 0,05 identik dengan '
          'Proposal UTS.'),
    ('b', 'xai_notaris.py — pelatihan ulang pipeline, TreeSHAP, LIME, dan '
          'pembuatan grafik.'),
    ('b', 'Kode_Tugas_11_Kelompok_02.ipynb — notebook reproducible untuk Colab '
          'atau Jupyter.'),
    ('b', 'hasil/xai.json dan hasil/mean_shap.csv — nilai SHAP, kasus, dan '
          'peringkat fitur.'),
    ('b', 'gambar/01_beeswarm.png, 02_mean_shap.png, kasus_TP/FN/FP.png — '
          'grafik 300 DPI.'),
    ('p', 'Cara menjalankan: pasang dependensi dari requirements_tugas_11.txt, '
          'lalu jalankan "python xai_notaris.py" dari folder tugas_11.'),
])

kunci()
nomor()
DOC.core_properties.title = ('Tugas 11 - XAI SHAP dan LIME - Kelompok 02 - '
                             'Kantor Notaris & PPAT Aries Buwana')
DOC.core_properties.author = 'Kelompok 02'
DOC.core_properties.subject = 'Explainable AI pada model keterlambatan akta'
DOC.save(str(OUT))
print('DOCX:', OUT)
