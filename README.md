# Optimasi Keputusan Jual-Beli Emas (XAU/USD) 

Proyek ini merupakan implementasi eksperimental untuk membandingkan kinerja tiga algoritma: **Brute Force**, **Dynamic Programming (DP)**, dan **Simulated Annealing (SA)** dalam menyelesaikan permasalahan optimasi keputusan jual-beli komoditas emas (XAU/USD) berdasarkan data historis. 

Proyek ini dikembangkan sebagai bagian dari pemenuhan tugas makalah mata kuliah **Analisis dan Strategi Algoritma Informatika UNDIP 2026**.

## Fitur Utama
* **Algoritma:** Membandingkan pendekatan komputasi pencarian solusi keseluruhan (*Brute Force*), optimasi memori (*Dynamic Programming*), dan optimasi termodinamika (*Simulated Annealing*).
* **Skenario:** Pengujian dilakukan pada variasi himpunan data ($N \in \{50, 100, 200, 321\}$ hari) dan kuota batas transaksi ($K \in \{1, 2, 3\}$).
* **Hyperparameter Tuning:** Mencakup *Grid Search* untuk menemukan parameter suhu dan laju pendinginan paling optimal untuk *Simulated Annealing*.
* **Visualisasi:** Menghasilkan 6 grafik perbandingan waktu komputasi (skala logaritmik) dan total profit.

## Teknologi yang Digunakan
* **Bahasa:** Python 3.12
* **Library:** `pandas` (konversi CSV), `matplotlib` (visualisasi data), `numpy`, `itertools`.
* **Sumber Data:** Data historis harga emas global (XAU/USD) periode Januari 2025 - Maret 2026.

## Struktur File
* `experiment_results.csv` : Hasil komputasi dari eksekusi algoritma.
* `sa_tuning_results.csv` : Log hasil *hyperparameter tuning* algoritma SA.
* `gold_trading.py` : File utama untuk perbandingan ketiga algoritma.
* `grafik_tuning.py` : Skrip untuk plotting hasil tuning setiap kombinasi parameter.
* `grafik_komparasi.py` : Skrip untuk menghasilkan grafik perbandingan waktu dan profit.
* `konversi.py` : Skrip utilitas untuk konversi dataset Excel ke CSV.
* `grafik_waktu_K*.png` & `grafik_profit_K*.png` : Hasil visualisasi data.

## Cara Penggunaan
1. Pastikan Python dan *library* yang dibutuhkan sudah ter-*install*:
   ```bash
   pip install pandas matplotlib numpy openpyxl
2. Jalankan ketiga algoritma melalui perintah komputasi:
    ```bash
    python gold trading.py
    python grafik_tuning.py
    python grafik_komparasi.py
   (Log metrik waktu komputasi dan margin profit akan dicetak di terminal. Data hasil kalkulasi ini juga akan diekspor otomatis ke dalam file output: experiment_results.csv dan sa_tuning_results.csv).

© 2026 Annis Fakhiroh Akbar — Departemen Informatika, Universitas Diponegoro. All Rights Reserved.