# Tugas 12 — Komparasi Final, Error Analysis XAI, & Target Jurnal SINTA

**Objek:** Kantor Notaris & PPAT Aries Buwana
**Tenggat:** Kamis, 10 Desember 2026, 23.59 WIB

## Berkas

| Berkas | Keterangan |
|---|---|
| `Tugas_12_Kelompok_02_NOTARIS_PPAT.pdf` | Laporan final (8 halaman) |
| `Tugas_12_Kelompok_02_NOTARIS_PPAT.docx` | Versi Word |
| `Kode_Tugas_12_Kelompok_02.zip` | Kode, hasil, gambar, template jurnal |
| `Kode_Tugas_12_Kelompok_02.ipynb` | Notebook reproducible |
| `analisis_final.py` | Komparasi 8 model + latensi |
| `analisis_error5.py` | 5 kasus error + SHAP/LIME |
| `susun_tabel.py` | Konsolidasi metrik + grafik |
| `jurnal/` | Template resmi JUTEI dan JTI UTU |

## Hasil utama

| Model | Ambang | Macro F1 | ROC-AUC | PR-AUC | Waktu (ms) |
|---|---|---|---|---|---|
| Logistic Regression | 0,50 | 0,443 | 0,429 | 0,199 | 0,42 |
| Decision Tree default | 0,50 | 0,444 | 0,442 | 0,194 | 0,20 |
| Decision Tree tuned | 0,05 | 0,378 | 0,413 | 0,190 | 0,31 |
| Random Forest | 0,50 | 0,424 | 0,397 | 0,197 | 34,06 |
| Gradient Boosting | 0,50 | 0,404 | 0,365 | 0,176 | 0,47 |
| Histogram GB | 0,50 | 0,433 | 0,529 | 0,233 | 1,94 |
| MLP Baseline | 0,39 | 0,254 | 0,425 | 0,238 | 0,10 |
| MLP Regularized | 0,39 | 0,339 | 0,426 | 0,245 | 0,19 |

Biaya kesalahan (FN:FP = 10:1): DT tuned 39; MLP 42,2; HGB 70.

## Lima kasus error

| Kasus | ID | Profil | Akar masalah |
|---|---|---|---|
| TP | BRK_0167 | Keputusan Yayasan, SLA 21, durasi 29 | Benar karena kalender, bukan SLA |
| FN1 | BRK_0001 | Kuasa, SLA 5, durasi 10 | Skor 0,045 tepat di bawah ambang |
| FN2 | BRK_0075 | PKR PT, SLA 14, durasi 18 | Skor 0,000; model buta SLA |
| FP1 | BRK_0145 | PPJB, SLA 10, durasi 8 | Indikator PPJB +0,298 |
| FP2 | BRK_0017 | PKR PT, SLA 14, durasi 14 | Kalender + kategori |

## Jurnal target

| Prioritas | Jurnal | SINTA | Biaya | Template |
|---|---|---|---|---|
| Utama | JUTEI (UKDW) | 4 | Rp 0 | `jurnal/Template_JUTEI.docx` |
| Cadangan | JTI (UTU) | 4 | Rp 0 | `jurnal/Template_JTI_UTU.docx` |

- JUTEI: https://jutei.ukdw.ac.id
- JTI: https://journal.utu.ac.id/index.php/jti

## Cara menjalankan

```bash
cd tugas_12
pip install -r requirements_tugas_12.txt
python analisis_final.py
python analisis_error5.py
python susun_tabel.py
```

## Repositori

https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02
