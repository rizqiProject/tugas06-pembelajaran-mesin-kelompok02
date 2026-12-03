# Tugas 11 — XAI (SHAP & LIME) — Kelompok 02

**Objek:** Kantor Notaris & PPAT Aries Buwana
**Model:** Decision Tree tuned (UTS/Tugas 06) — Macro F1 0,378; ROC-AUC 0,413; PR-AUC 0,190; ambang 0,05
**Metode:** TreeSHAP + LIME Tabular

## Berkas

| Berkas | Keterangan |
|---|---|
| `Tugas_11_Kelompok_02_NOTARIS_PPAT.pdf` | Laporan final (7 halaman) |
| `Tugas_11_Kelompok_02_NOTARIS_PPAT.docx` | Versi Word |
| `Kode_Tugas_11_Kelompok_02.ipynb` | Notebook reproducible |
| `Kode_Tugas_11_Kelompok_02.zip` | Paket kode + hasil + gambar |
| `xai_notaris.py` | Skrip analisis XAI |
| `hasil/xai.json` | Nilai SHAP, kasus, audit |
| `gambar/` | Beeswarm, mean |SHAP|, tiga kasus SHAP vs LIME |

## Temuan utama

1. **Tidak ada leakage.** Tidak ada fitur pasca-kejadian; kontribusi fitur terbesar 17,6% (jauh di bawah 80%).
2. **Shortcut kalender.** Model hanya memakai kategori akta (36,5%), hari masuk (35,6%), dan siklus bulan (27,9%). Fitur beban kerja (SLA, antrean, penghadap, RUPS) menyumbang **0%**.
3. **TP BRK_0167** benar diprediksi, tetapi alasannya musiman/kalender, bukan durasi 29 hari vs SLA 21.
4. **FN BRK_0001** (SLA 5 hari, terlambat 5 hari) terlewat karena skor 0,045 tepat di bawah ambang dan SLA tidak dipakai model.
5. **FP BRK_0145** (PPJB, selesai tepat waktu) ditandai berisiko 0,600 hanya karena indikator PPJB.

## Bukti tambahan

- **Gambar 1.3** agregasi per kelompok fitur: beban kerja 0%.
- **Tabel daun pohon**: TP 5/16, FN 1/22, FP 3/5 — menjelaskan probabilitas kasar.
- **Stabilitas LIME**: 4/5, 4/5, 5/5 fitur bertahan pada tiga seed.
- **Kesepakatan SHAP vs LIME**: Jaccard top-5 rata-rata 0,518 (0,25–0,67).
- **Rincian error per kategori**: 3/3 PPJB dan 12/17 PKR PT menjadi false positive.
- **Model card** dan **contoh payload JSON** untuk integrasi Streamlit.
- **Glosarium fitur** untuk pembaca non-teknis.

## Lima rekomendasi

1. Ambang khusus per kategori (PPJB 0,25; PKR PT 0,10; lain 0,05).
2. Wajibkan fitur beban kerja pada model UAS.
3. Override manual untuk SLA ≤ 7 hari.
4. Audit bulanan distribusi SHAP dan deteksi drift.
5. Tampilkan penjelasan SHAP + pembanding LIME di Streamlit.

## Cara menjalankan

```bash
cd tugas_11
pip install -r requirements_tugas_11.txt
python xai_notaris.py
```

## Repositori

https://github.com/rizqiProject/tugas06-pembelajaran-mesin-kelompok02
