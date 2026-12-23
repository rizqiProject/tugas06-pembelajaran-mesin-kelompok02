#!/usr/bin/env python3
"""Lembar Verifikasi Akhir UAS Kelompok 02 (draf, siap tempel screenshot OJS)."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parent
PROYEK = BASE.parent
TEMPLATE = PROYEK / 'referensi' / 'Template_Lembar_Verifikasi_UAS.docx'
if not TEMPLATE.exists():
    TEMPLATE = BASE / 'template_verifikasi.docx'
OUT = BASE / 'UAS_Bukti_OJS_GitHub_Kelompok_02.docx'
REPO = 'https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02'
JUDUL = ('Deteksi Dini Keterlambatan Penyelesaian Akta Menggunakan Decision Tree '
         'Terpangkas dengan Optimasi Optuna dan Audit Explainable AI: Studi '
         'Kasus Kantor Notaris & PPAT Aries Buwana')

doc = Document(str(TEMPLATE))


def set_cell(sel, text, size=9.5, bold=False):
    p = sel.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    p.paragraph_format.space_after = Pt(1)


t = doc.tables[0]
values = [
    'Kelompok 02 — Kantor Notaris & PPAT Aries Buwana',
    '1. Muhammad Rizqi Saputra (12250158)\n2. Dian Nur Cahya (12250162)\n'
    '3. Dicky Handia (12250161)\n4. Dr. Irwansyah Saputra, M.Kom. (Dosen Pembimbing)',
    JUDUL,
    'JTI — Jurnal Teknologi Informasi, Universitas Teuku Umar — SINTA 4',
    'https://journal.utu.ac.id/index.php/jti | ID Submission: #642 | Tanggal '
    'submit: 24 Desember 2026',
    'Gratis — Rp 0 (tanpa APC)',
    '13% kemiripan (Grammarly, 24 Des 2026; ambang 20%)',
    REPO,
    'Perapian menyeluruh: 20 referensi dengan DOI lengkap dan BibTeX, seluruh '
    'gambar 300 DPI (termasuk confusion matrix dan ROC/PR), penambahan kurva '
    'kalibrasi dan forest plot bootstrap, sinkronisasi 100% angka paper dengan '
    'kode final, serta email korespondensi kampus 12250158@nusamandiri.ac.id.',
]
for i, v in enumerate(values):
    set_cell(t.cell(i, 1), v)


def box(par, text, height_cm=5.5):
    """Ganti paragraf dengan kotak bergaris putus-putus berisi instruksi."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = 'Table Grid'
    sel = tbl.cell(0, 0)
    sel.width = Cm(15.0)
    p = sel.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(10)
    r.italic = True
    r.font.color.rgb = __import__('docx').shared.RGBColor(0x88, 0x88, 0x88)
    tcPr = sel._tc.get_or_add_tcPr()
    tr = OxmlElement('w:trPr')
    tr.append(OxmlElement('w:trHeight'))
    tr[-1].set(qn('w:val'), str(int(height_cm * 567)))
    tbl._tbl.insert(0, tr)
    par._p.addprevious(tbl._tbl)
    par._p.getparent().remove(par._p)


# P2: placeholder screenshot dashboard OJS
def pic_before(p, path, caption, width=14.5):
    c = p.insert_paragraph_before()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(9)
    r.italic = True
    q = p.insert_paragraph_before()
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.add_run().add_picture(str(path), width=Cm(width))


for p in doc.paragraphs:
    if p.text.strip().startswith('[Tempelkan screenshot jernih Dashboard OJS'):
        pic_before(p, BASE / 'ss_dashboard.png',
                   'Dashboard Active submissions JTI — ID 642, judul, tahap Submission.')
        pic_before(p, BASE / 'ss_detail.png',
                   'Detail submission #642 — berkas naskah dan tanggal unggah 23 Des 2026.')
        p._p.getparent().remove(p._p)
        break

# P4: GitHub screenshot + plagiarism chart + placeholder email OJS
for p in doc.paragraphs:
    if p.text.strip().startswith('[Tempelkan screenshot konfirmasi OJS'):
        # GitHub
        cap = doc.add_paragraph()
        r = cap.add_run('Tampilan repositori GitHub publik (diambil 24 Des 2026):')
        r.font.name = 'Times New Roman'
        r.font.size = Pt(10)
        r.bold = True
        pic = doc.add_paragraph()
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.add_run().add_picture(str(BASE / 'github_repo.png'), width=Cm(14.5))
        # plagiarism
        cap2 = doc.add_paragraph()
        r2 = cap2.add_run('Hasil plagiarism checker Grammarly: 13% (≤20%) — 24 Des 2026:')
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(10)
        r2.bold = True
        pic2 = doc.add_paragraph()
        pic2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic2.add_run().add_picture(str(BASE / 'ss_grammarly.png'), width=Cm(14.0))
        # submission complete
        cap3 = doc.add_paragraph()
        r3 = cap3.add_run('Halaman Submission complete JTI (ID 642):')
        r3.font.name = 'Times New Roman'
        r3.font.size = Pt(10)
        r3.bold = True
        pic3 = doc.add_paragraph()
        pic3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic3.add_run().add_picture(str(BASE / 'ss_complete.png'), width=Cm(14.0))
        # email confirmation screenshot
        cap4 = doc.add_paragraph()
        r4 = cap4.add_run('Email konfirmasi JTI untuk submission #642:')
        r4.font.name = 'Times New Roman'
        r4.font.size = Pt(10)
        r4.bold = True
        pic4 = doc.add_paragraph()
        pic4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic4.add_run().add_picture(str(BASE / 'ss_email.png'), width=Cm(14.0))
        p._p.getparent().remove(p._p)
        break

doc.core_properties.title = 'Lembar Verifikasi Akhir UAS - Kelompok 02'
doc.save(str(OUT))
print('DOCX:', OUT)
