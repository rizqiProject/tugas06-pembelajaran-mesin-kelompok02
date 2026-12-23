#!/usr/bin/env python3
"""Deck presentasi UAS Kelompok 02 (10 slide, 16:9)."""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
G = PROYEK / 'tugas_13' / 'gambar'
OUT = BASE / 'UAS_Slide_ML_Kelompok_02_NOTARIS_PPAT.pptx'

NAVY = RGBColor(0x0F, 0x2A, 0x44)
TEAL = RGBColor(0x1F, 0x6F, 0x78)
ORANGE = RGBColor(0xE0, 0x8A, 0x2C)
LIGHT = RGBColor(0xF4, 0xF7, 0xFA)
GRAY = RGBColor(0x5B, 0x6B, 0x7B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x1F, 0x29, 0x33)
GREEN = RGBColor(0x2F, 0x7D, 0x5C)
RED = RGBColor(0xBD, 0x49, 0x3F)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    if line:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def text(slide, x, y, w, h, s, size=18, bold=False, color=DARK,
         align=PP_ALIGN.LEFT, font='Calibri', anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    lines = s.split('\n')
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        r.font.name = font
    return tb


def header(slide, title, kicker=None, num=None):
    bg(slide, WHITE)
    rect(slide, 0, 0, 13.333, 0.12, NAVY, shape=MSO_SHAPE.RECTANGLE)
    if kicker:
        text(slide, 0.6, 0.32, 9, 0.3, kicker.upper(), size=11, bold=True, color=ORANGE)
    text(slide, 0.6, 0.62, 11.6, 0.7, title, size=27, bold=True, color=NAVY)
    rect(slide, 0.6, 1.36, 1.2, 0.06, ORANGE, shape=MSO_SHAPE.RECTANGLE)
    # footer
    rect(slide, 0, 7.18, 13.333, 0.32, LIGHT, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 0.6, 7.24, 8, 0.22,
         'UAS Pembelajaran Mesin — Kelompok 02 — Kantor Notaris & PPAT Aries Buwana',
         size=9, color=GRAY)
    if num is not None:
        text(slide, 12.2, 7.24, 0.6, 0.22, str(num), size=9, color=GRAY, align=PP_ALIGN.RIGHT)


def bullets(slide, x, y, w, items, size=15, color=DARK, gap=0.42, bullet_color=TEAL):
    yy = y
    for it in items:
        rect(slide, x, yy + 0.09, 0.11, 0.11, bullet_color, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.25, yy, w - 0.25, gap, it, size=size, color=color)
        yy += gap


def picture(slide, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw['width'] = Inches(w)
    if h:
        kw['height'] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def stat_card(slide, x, y, w, h, angka, label, color=TEAL):
    rect(slide, x, y, w, h, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
    text(slide, x + 0.2, y + 0.15, w - 0.4, 0.6, angka, size=32, bold=True, color=color)
    text(slide, x + 0.2, y + 0.85, w - 0.4, h - 0.95, label, size=12, color=GRAY)


# ------------------------------------------------------------------ 1
s = add_slide()
bg(s, NAVY)
rect(s, 0, 0, 0.18, 7.5, ORANGE, shape=MSO_SHAPE.RECTANGLE)
text(s, 0.8, 0.9, 11.8, 0.4, 'UAS PEMBELAJARAN MESIN • MINGGU 14', size=13, bold=True, color=ORANGE)
text(s, 0.8, 1.5, 11.8, 2.1,
     'Deteksi Dini Keterlambatan Penyelesaian Akta Menggunakan Decision Tree '
     'Terpangkas dengan Optimasi Optuna dan Audit Explainable AI',
     size=33, bold=True, color=WHITE)
text(s, 0.8, 3.75, 11.8, 0.6,
     'Studi Kasus: Kantor Notaris & PPAT Aries Buwana, Jakarta Barat',
     size=18, color=RGBColor(0xCF, 0xE3, 0xEC))
text(s, 0.8, 4.75, 11.8, 1.2,
     'Muhammad Rizqi Saputra • Dian Nur Cahya • Dicky Handia\n'
     'Dr. Irwansyah Saputra, M.Kom. — Universitas Nusa Mandiri',
     size=15, color=WHITE)
rect(s, 0.8, 6.35, 3.6, 0.5, TEAL)
text(s, 0.95, 6.43, 3.4, 0.35, 'Target: JUTEI — SINTA 4', size=12, bold=True, color=WHITE)
text(s, 4.65, 6.43, 7.5, 0.35, 'Tenggat UAS: 24 Desember 2026', size=12, color=RGBColor(0xCF, 0xE3, 0xEC))

# ------------------------------------------------------------------ 2
s = add_slide()
header(s, 'Masalah: keterlambatan baru disadari saat tenggat sudah dekat', 'Latar belakang', 2)
stat_card(s, 0.6, 1.75, 3.7, 1.7, '169', 'berkas akta (2024–2026)\nsatu kantor mitra', TEAL)
stat_card(s, 4.55, 1.75, 3.7, 1.7, '33 (19,5%)', 'berkas melewati SLA\nkelas minoritas', ORANGE)
stat_card(s, 8.5, 1.75, 4.2, 1.7, '80,5%', 'akurasi jika selalu menebak\n"tepat waktu" — recall 0', RED)
bullets(s, 0.6, 3.85, 12.0, [
    'Prioritas harian masih ditentukan pengalaman staf; belum ada peringatan dini berbasis data.',
    'Satu berkas terlambat berdampak ke klien, bank, dan reputasi; satu alarm palsu hanya menambah pemeriksaan.',
    'Ambang default 0,50 menghasilkan recall 0,000 — model tidak menandai satu pun keterlambatan.',
    'Pertanyaan riset: model apa yang berguna, ambang mana yang tepat, dan fitur apa yang sebenarnya dipakai?',
], size=15, gap=0.55)

# ------------------------------------------------------------------ 3
s = add_slide()
header(s, 'Gap riset & tujuan', 'Posisi terhadap literatur', 3)
cards = [
    ('Gap 1 — Domain', 'Literatur notaris bersifat normatif [1]; prediksi keterlambatan baru ada di faktur/kredit [2]–[4].'),
    ('Gap 2 — Model', 'Perdebatan tabular: pohon vs deep learning [5]–[7] perlu uji empiris pada data kecil.'),
    ('Gap 3 — Ambang', 'Ambang optimal ≠ 0,50 dan bergantung biaya FN:FP [3], [4], [8], [9].'),
    ('Gap 4 — XAI', 'SHAP/LIME dipakai di kredit/kesehatan [10]–[14], jarang untuk mengaudit fitur domain.'),
]
for i, (h, b) in enumerate(cards):
    x = 0.6 + (i % 2) * 6.2
    y = 1.75 + (i // 2) * 1.55
    rect(s, x, y, 5.95, 1.35, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
    text(s, x + 0.2, y + 0.12, 5.5, 0.35, h, size=14, bold=True, color=TEAL)
    text(s, x + 0.2, y + 0.47, 5.55, 0.85, b, size=11.5, color=DARK)
rect(s, 0.6, 5.15, 12.1, 1.55, NAVY)
text(s, 0.85, 5.3, 11.6, 0.35, 'TUJUAN', size=12, bold=True, color=ORANGE)
text(s, 0.85, 5.65, 11.6, 0.95,
     'Pipeline bebas leakage • komparasi 8 model • kalibrasi ambang berbasis biaya • '
     'audit XAI yang mengungkap fitur yang benar-benar dipakai model.',
     size=14, color=WHITE)

# ------------------------------------------------------------------ 4
s = add_slide()
header(s, 'Dataset & pipeline bebas kebocoran', 'Metode', 4)
bullets(s, 0.6, 1.7, 5.8, [
    '169 berkas, 10 atribut mentah → 25 fitur setelah encoding.',
    'Label deterministik: terlambat = 1 bila durasi > SLA.',
    'Antrean dihitung dari histori data latih; imputer, scaler, encoder fit di train.',
    'Split UTS: 135 latih / 34 uji (seed 42); MLP 108/27.',
    'Tanpa SMOTE; pos_weight 4,14 untuk MLP.',
    'Ambang dipilih dari OOF F2 lalu dikunci sebelum test.',
], size=13, gap=0.62)
picture(s, G / 'fig1_pipeline.png', 6.7, 1.55, h=5.35)

# ------------------------------------------------------------------ 5
s = add_slide()
header(s, 'Model & optimasi: sederhana mengalahkan kompleks', 'Eksperimen', 5)
rect(s, 0.6, 1.7, 5.8, 2.2, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 0.8, 1.82, 5.4, 0.35, 'Decision Tree tuned — Optuna trial #13', size=14, bold=True, color=TEAL)
text(s, 0.8, 2.2, 5.4, 1.6,
     'gini • max_depth 6 • min_samples_leaf 3\nmin_samples_split 16 • ccp_alpha 0,003536\nmax_features log2 • class_weight None',
     size=13, color=DARK)
rect(s, 0.6, 4.1, 2.75, 1.25, NAVY)
text(s, 0.75, 4.2, 2.5, 0.35, 'CV Macro F1', size=11, color=RGBColor(0xCF, 0xE3, 0xEC))
text(s, 0.75, 4.52, 2.5, 0.6, '0,4467 → 0,5532', size=18, bold=True, color=WHITE)
rect(s, 3.55, 4.1, 2.85, 1.25, TEAL)
text(s, 3.7, 4.2, 2.6, 0.35, 'Peningkatan relatif', size=11, color=RGBColor(0xCF, 0xE3, 0xEC))
text(s, 3.7, 4.52, 2.6, 0.6, '+23,8%', size=24, bold=True, color=WHITE)
bullets(s, 0.6, 5.55, 5.8, [
    'Dua varian MLP (baseline vs regularized) diuji lima seed.',
    'MLP Regularized: BatchNorm + Dropout + AdamW + early stopping.',
], size=12, gap=0.42)
picture(s, G / 'fig8_optuna.png', 6.8, 1.8, w=5.9)

# ------------------------------------------------------------------ 6
s = add_slide()
header(s, 'Komparasi final: tidak ada model yang melewati ROC-AUC 0,53', 'Hasil', 6)
picture(s, G / 'fig2_dashboard.png', 0.5, 1.55, w=8.1)
rect(s, 8.85, 1.7, 3.95, 5.15, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 9.05, 1.85, 3.6, 0.35, 'TEMUAN KUNCI', size=11, bold=True, color=ORANGE)
text(s, 9.05, 2.25, 3.6, 4.4,
     'HGB: ROC-AUC 0,529\ntertinggi, tetapi recall 0\npada ambang 0,50.\n\n'
     'DT tuned: recall 0,714\ndengan F1 0,378.\n\n'
     'MLP: F1 0,339; variasi\nantar-seed besar.\n\n'
     'RF: 34 ms/prediksi —\n100× lebih lambat.',
     size=12.5, color=DARK)
text(s, 9.05, 6.3, 3.6, 0.4, 'Sumber: Tabel IV, V, VI', size=9.5, italic=True, color=GRAY)

# ------------------------------------------------------------------ 7
s = add_slide()
header(s, 'Biaya & error analysis: kesalahan dijelaskan kalender, bukan SLA', 'Hasil kritis', 7)
text(s, 0.6, 1.6, 5.9, 0.35, 'Biaya relatif (FN:FP = 10:1)', size=13, bold=True, color=TEAL)
tbl = [('Model', 'FN', 'FP', 'Biaya'),
       ('DT tuned (0,05)', '2', '19', '39'),
       ('MLP Regularized', '2,4', '18,2', '42,2'),
       ('HGB (0,50)', '7', '0', '70')]
for i, row in enumerate(tbl):
    y = 2.0 + i * 0.48
    c = NAVY if i == 0 else (LIGHT if i % 2 else WHITE)
    rect(s, 0.6, y, 5.8, 0.44, c, shape=MSO_SHAPE.RECTANGLE,
         line=RGBColor(0xDD, 0xE3, 0xE8))
    for j, v in enumerate(row):
        text(s, 0.7 + j * 1.45, y + 0.07, 1.4, 0.3, v, size=11,
             bold=(i == 0), color=WHITE if i == 0 else DARK)
text(s, 0.6, 4.15, 5.9, 0.35, 'Lima kasus kritis', size=13, bold=True, color=TEAL)
bullets(s, 0.6, 4.55, 5.9, [
    'TP BRK_0167: benar karena musiman, bukan SLA.',
    'FN BRK_0001 (SLA 5) dan BRK_0075: SLA tidak dipakai model.',
    'FP BRK_0145 (PPJB) dan BRK_0017: kategori memicu alarm.',
], size=11, gap=0.5)
picture(s, G / 'fig6_case_FN1.png', 6.75, 1.6, h=4.7)
text(s, 6.8, 6.35, 5.9, 0.35, 'Kasus FN BRK_0001 — SHAP vs LIME', size=9.5, italic=True, color=GRAY)

# ------------------------------------------------------------------ 8
s = add_slide()
header(s, 'Audit XAI: fitur beban kerja menyumbang 0%', 'Explainable AI', 8)
rect(s, 0.6, 1.65, 3.9, 1.35, NAVY)
text(s, 0.8, 1.78, 3.5, 0.55, '0%', size=38, bold=True, color=ORANGE)
text(s, 0.8, 2.35, 3.5, 0.55, 'kontribusi fitur beban kerja\n(SLA, antrean, penghadap, RUPS)', size=11, color=WHITE)
rect(s, 0.6, 3.15, 3.9, 1.35, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 0.8, 3.25, 3.5, 0.3, '63,5%', size=26, bold=True, color=TEAL)
text(s, 0.8, 3.72, 3.5, 0.65, 'kontribusi kalender\n(hari + bulan)', size=11, color=GRAY)
text(s, 0.6, 4.75, 4.0, 1.8,
     'Model mempelajari "kapan" dan "akta apa", bukan "seberapa berat". '
     'Ini shortcut kalender — bukan leakage, tetapi cacat desain fitur.',
     size=13, color=DARK)
picture(s, G / 'fig4_grup.png', 4.85, 1.65, w=4.2)
picture(s, G / 'fig5_beeswarm.png', 9.2, 1.65, w=3.7)

# ------------------------------------------------------------------ 9
s = add_slide()
header(s, 'Rekomendasi, keterbatasan, & kesimpulan', 'Implikasi', 9)
recs = [
    ('1', 'Ambang per kategori: PPJB 0,25; PKR PT 0,10; lain 0,05.'),
    ('2', 'Wajibkan fitur beban kerja pada model UAS.'),
    ('3', 'Override manual untuk SLA ≤ 7 hari.'),
    ('4', 'Audit drift SHAP bulanan; porsi kalender < 50%.'),
    ('5', 'Tampilkan Top-3 alasan + pembanding LIME di dashboard.'),
]
for i, (n, t) in enumerate(recs):
    y = 1.7 + i * 0.72
    rect(s, 0.6, y, 0.5, 0.5, TEAL, shape=MSO_SHAPE.OVAL)
    text(s, 0.6, y + 0.08, 0.5, 0.3, n, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, 1.25, y + 0.05, 5.6, 0.6, t, size=12.5, color=DARK)
rect(s, 7.2, 1.7, 5.55, 2.6, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 7.4, 1.82, 5.2, 0.35, 'KESIMPULAN', size=11, bold=True, color=ORANGE)
text(s, 7.4, 2.2, 5.2, 1.95,
     'Model klasik tetap lebih berguna pada data kecil. Kontribusi utama: '
     'audit XAI mengungkap shortcut fitur yang tidak terlihat dari metrik.',
     size=12.5, color=DARK)
rect(s, 7.2, 4.5, 5.55, 1.9, NAVY)
text(s, 7.4, 4.62, 5.2, 0.35, 'KETERBATASAN', size=11, bold=True, color=ORANGE)
text(s, 7.4, 4.98, 5.2, 1.3,
     '34 berkas uji, 7 positif, label biner, satu kantor, probabilitas kasar per daun.',
     size=12, color=WHITE)

# ------------------------------------------------------------------ 10
s = add_slide()
header(s, 'Status submit OJS & repositori', 'Penutup', 10)
rect(s, 0.6, 1.7, 6.0, 2.1, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 0.85, 1.82, 5.5, 0.35, 'JURNAL TARGET', size=11, bold=True, color=ORANGE)
text(s, 0.85, 2.2, 5.5, 1.4,
     'JUTEI — Jurnal Terapan Teknologi Informasi\nSINTA 4 • Universitas Kristen Duta Wacana\nhttps://jutei.ukdw.ac.id\nBiaya: Rp 0 (tanpa APC)',
     size=12.5, color=DARK)
rect(s, 6.85, 1.7, 5.9, 2.1, LIGHT, line=RGBColor(0xDD, 0xE3, 0xE8))
text(s, 7.1, 1.82, 5.4, 0.35, 'REPOSITORI PUBLIK', size=11, bold=True, color=ORANGE)
text(s, 7.1, 2.2, 5.4, 1.4,
     'github.com/rizqiProject/\ntugas06-pembelajaran-mesin-kelompok02\n\nKode, hasil, grafik, dan paper tersedia.',
     size=12.5, color=DARK)
rect(s, 0.6, 4.1, 12.15, 1.5, NAVY)
text(s, 0.9, 4.25, 11.6, 0.4, 'TERIMA KASIH', size=20, bold=True, color=WHITE)
text(s, 0.9, 4.75, 11.6, 0.6,
     'Diskusi & tanya jawab — Kelompok 02, Pembelajaran Mesin KG.043.10.A',
     size=14, color=RGBColor(0xCF, 0xE3, 0xEC))
text(s, 0.6, 5.85, 12.1, 0.8,
     'Catatan: ID submission OJS dan tangkapan layar dashboard dilampirkan pada Lembar Verifikasi UAS.',
     size=11, italic=True, color=GRAY)

prs.core_properties.title = 'UAS Slide - Kelompok 02 - Deteksi Dini Keterlambatan Penyelesaian Akta'
prs.core_properties.author = 'Kelompok 02'
prs.save(str(OUT))
print('PPTX:', OUT, 'slides:', len(prs.slides))
