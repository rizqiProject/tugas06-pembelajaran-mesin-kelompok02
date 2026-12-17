# Tugas 13 — Full Paper OJS JUTEI — Kelompok 02

**Judul:** Deteksi Dini Keterlambatan Penyelesaian Akta Menggunakan Decision Tree
Terpangkas dengan Optimasi Optuna dan Audit Explainable AI: Studi Kasus Kantor
Notaris & PPAT Aries Buwana

**Template:** JUTEI (Jurnal Terapan Teknologi Informasi, UKDW) — SINTA 4, gratis
**Tenggat:** Kamis, 17 Desember 2026, 23.59 WIB

## Berkas

| Berkas | Keterangan |
|---|---|
| `Tugas_13_FullPaper_ML_Kelompok_02_NOTARIS_PPAT.pdf` | Full paper 10 halaman |
| `Tugas_13_FullPaper_ML_Kelompok_02_NOTARIS_PPAT.docx` | Versi Word (template JUTEI) |
| `Kode_Final_Tugas_13_Kelompok_02.zip` | Seluruh kode, hasil, gambar, template jurnal |
| `Kode_Final_Tugas_13_Kelompok_02.ipynb` | Notebook reproducible |
| `buat_fullpaper.py` | Perakit full paper dua kolom |
| `gambar/` | 11 gambar 300 DPI |

## Isi paper

- Judul Indonesia + Inggris, 4 penulis (termasuk Dr. Irwansyah Saputra, M.Kom.)
- Abstrak Inggris 213 kata + Intisari 212 kata
- I. Pendahuluan, II. Metode, III. Hasil dan Pembahasan, IV. Kesimpulan
- 11 tabel, 13 gambar 300 DPI, 20 referensi (17 terbit 2021–2026; 18 jurnal)
- Dashboard komparasi (metrik + kurva biaya + radar), kurva kalibrasi, forest plot bootstrap, grafik SHAP (mean, grup, beeswarm)
- Ucapan terima kasih, konflik kepentingan, pendanaan, deklarasi AI, kontribusi penulis

## Angka kunci

| Model | F1 | ROC | PR | Waktu |
|---|---|---|---|---|
| DT tuned (0,05) | 0,378 | 0,413 | 0,190 | 0,31 ms |
| HGB (0,50) | 0,433 | 0,529 | 0,233 | 1,94 ms |
| MLP Regularized (0,39) | 0,339 | 0,426 | 0,245 | 0,19 ms |

Biaya 10:1 → DT 39; MLP 42,2; HGB 70. XAI: beban kerja 0%.

## Cara membangun ulang

```bash
cd tugas_13
pip install -r requirements_tugas_13.txt
python buat_fullpaper.py
./ekspor_pdf.sh
```

## Repositori

https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02
