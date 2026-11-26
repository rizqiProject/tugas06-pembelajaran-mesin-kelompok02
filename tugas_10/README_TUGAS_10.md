# Tugas 10 — Deep Learning MLP — Kelompok 02

**Objek:** Kantor Notaris & PPAT Aries Buwana
**Jalur:** A — Tabular MLP (klasifikasi biner keterlambatan akta)
**Tenggat:** Kamis, 26 November 2026, 23.59 WIB

## Berkas

| Berkas | Keterangan |
|---|---|
| `Tugas_10_Kelompok_02_NOTARIS_PPAT.pdf` | Laporan final (7 halaman) |
| `Tugas_10_Kelompok_02_NOTARIS_PPAT.docx` | Versi Word |
| `Kode_Tugas_10_Kelompok_02.ipynb` | Notebook reproducible |
| `Kode_Tugas_10_Kelompok_02.zip` | Paket kode + hasil + gambar |
| `eksperimen_mlp.py` | Skrip utama eksperimen |
| `hasil/metrik.json` | Seluruh angka mentah |
| `gambar/` | Learning curve, confusion matrix, perbandingan |

## Protokol

- Dataset 169 berkas; label keterlambatan dari aturan SLA.
- Test 34 berkas identik dengan Proposal UTS (seed 42).
- Train 108 / validation 27 (stratified, seed 42).
- Imputer, OneHotEncoder, StandardScaler hanya di-fit pada train.
- Dua varian MLP, lima seed, ambang dipilih dari validation.

## Hasil utama

| Model | Macro F1 | Recall | PR-AUC | ROC-AUC | Waktu |
|---|---|---|---|---|---|
| Decision Tree UTS (135 train) | 0,378 | 0,714 | 0,190 | 0,413 | 0,21 s |
| Decision Tree retrain (108) | 0,294 | 0,714 | 0,174 | 0,341 | 0,19 s |
| MLP Baseline (5 seed) | 0,254 ± 0,058 | 0,800 | 0,238 | 0,425 | 5,97 s |
| MLP Regularized (5 seed) | 0,339 ± 0,161 | 0,657 | 0,245 | 0,427 | 3,38 s |

Kesimpulan: Deep Learning belum mengungguli Decision Tree pada Macro F1, tetapi
unggul tipis pada ROC-AUC dan PR-AUC. Variasi antar-seed besar karena hanya
21 contoh positif pada data latih.

## Cara menjalankan

```bash
cd tugas_10
pip install -r requirements_tugas_10.txt
python eksperimen_mlp.py
```

Di Google Colab, gunakan `Kode_Tugas_10_Kelompok_02.ipynb`.

## Repositori

https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02
