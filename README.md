# 📦 Monitoring Stok Gudang — Dashboard Interaktif dengan Bokeh Server

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Bokeh](https://img.shields.io/badge/Bokeh-3.x-E6522C)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![Status](https://img.shields.io/badge/status-selesai-12A150)

Aplikasi web interaktif untuk memantau **stok harian 3 gudang dan 10 produk selama 6 bulan**. Pengguna dapat memfilter gudang, produk, dan periode, lalu melihat tren stok, rata-rata stok, serta produk mana saja yang **perlu restock** berdasarkan batas stok minimum. Dibangun murni dengan Python (Bokeh Server + pandas), tanpa menulis JavaScript.

> **Studi Kasus 3 — Mata kuliah Visualisasi Data (CAK4XBB3)**, Program Studi S1 Informatika, Fakultas Informatika, Telkom University.

![Tampilan dashboard](screenshots/dashboard.png)

🎬 **Video demo:** _(tambahkan tautan rekaman demo di sini)_

---

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| **Filter gudang** | `Select` untuk memilih salah satu dari 3 gudang (Jakarta, Bandung, Surabaya) |
| **Filter produk** | `MultiSelect` untuk membandingkan satu atau beberapa produk sekaligus |
| **Filter periode** | `DateRangeSlider` untuk memilih rentang tanggal |
| **Line chart** | Tren stok harian per produk, dengan warna tetap per produk |
| **Bar chart** | Stok rata-rata per produk pada periode terpilih |
| **Batas stok minimum** | Garis `Span` merah putus-putus di kedua chart, zona bahaya diarsir, dan slider untuk mengubah batasnya |
| **Label "Perlu restock"** | Produk dengan rata-rata stok di bawah batas diberi warna merah dan label peringatan |
| **Kartu KPI** | Gudang aktif, rata-rata stok, jumlah produk perlu restock, dan stok harian terendah |
| **Panel status stok** | Daftar produk yang perlu restock beserta rata-rata stoknya |
| **Hover tooltip** | Menampilkan produk, tanggal, dan jumlah stok pada titik yang disorot |
| **Legend interaktif** | Klik nama produk di legend untuk menyembunyikan atau menampilkan garisnya |
| **Reset filter** | Satu tombol untuk mengembalikan semua filter ke nilai awal |

<table>
  <tr>
    <td width="50%"><img src="screenshots/filter-surabaya.png" alt="Filter Gudang Surabaya"/><br/><sub>Filter gudang dan produk lain: 4 dari 6 produk perlu restock</sub></td>
    <td width="50%"><img src="screenshots/hover-tooltip.png" alt="Hover tooltip"/><br/><sub>Hover tooltip pada line chart, lengkap dengan garis batas minimum</sub></td>
  </tr>
</table>

---

## 🚀 Cara Menjalankan

### 1. Prasyarat
- Python 3.9 atau lebih baru
- pip

### 2. Clone atau unduh project, lalu masuk ke foldernya
```bash
cd nama-folder-project
```

### 3. (Disarankan) Buat virtual environment
```bash
# macOS / Linux
python -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Install dependensi
```bash
pip install -r requirements.txt
```

### 5. Jalankan aplikasi
```bash
bokeh serve --show app.py
```
Browser akan terbuka otomatis di `http://localhost:5006/app`. Jika tidak, buka alamat tersebut secara manual.

> **Port sudah dipakai?** Jalankan dengan port lain: `bokeh serve --show app.py --port 5007`
>
> **Perintah `bokeh` tidak ditemukan?** Gunakan `python -m bokeh serve --show app.py`.

---

## 🧭 Cara Memakai Dashboard

1. Pilih **Gudang** pada dropdown.
2. Pilih **Produk** pada daftar. Tahan `Ctrl` (Windows/Linux) atau `Cmd` (macOS) sambil klik untuk memilih lebih dari satu.
3. Geser **Periode** untuk mempersempit rentang tanggal. Chart dan KPI diperbarui saat slider dilepas.
4. Geser **Batas stok minimum** untuk melihat produk mana yang masuk kategori *Perlu restock*.
5. Arahkan kursor ke garis untuk melihat detail stok, atau klik nama produk di legend untuk menyembunyikannya.
6. Klik **Reset filter** untuk kembali ke tampilan awal.

---

## 🧠 Cara Kerja

```
Data sintetik (pandas)
        │
        ▼
 Widgets (Select, MultiSelect, DateRangeSlider, Slider)
        │  on_change / value_throttled
        ▼
 refresh()  ──►  filter DataFrame (gudang + produk + periode)
        │
        ├─► ColumnDataSource per produk  ──►  Line chart + hover + legend
        ├─► ColumnDataSource bar         ──►  Bar chart + label "Perlu restock"
        ├─► Span / BoxAnnotation         ──►  Garis dan zona batas stok minimum
        └─► Div (HTML)                   ──►  Kartu KPI + panel status stok
```

- **Data.** Dibuat dengan `numpy` (seed tetap, hasilnya selalu sama) untuk 3 gudang × 10 produk × 183 hari (1 Jun – 30 Nov 2026), dengan pola stok turun karena penjualan dan naik saat restock.
- **Aturan "Perlu restock".** Sebuah produk ditandai jika **rata-rata stok pada periode terpilih** lebih kecil daripada batas stok minimum. Nilai ini sama dengan tinggi bar pada bar chart.
- **Server callback.** Setiap perubahan widget memanggil satu fungsi `refresh()` di Python yang memfilter data dan memperbarui semua chart, sehingga logika tetap terpusat dan mudah dibaca.

---

## 🗂️ Struktur Project

```
.
├── app.py                # Aplikasi Bokeh Server (seluruh logika dan tampilan)
├── requirements.txt      # Dependensi Python
├── README.md
└── screenshots/
    ├── dashboard.png
    ├── filter-surabaya.png
    └── hover-tooltip.png
```

---

## 🔧 Kustomisasi

**Memakai data sungguhan (CSV).** Ganti pemanggilan `generate_data()` di `app.py` dengan pembacaan file Anda, selama kolomnya `tanggal`, `gudang`, `produk`, dan `stok`:

```python
df = pd.read_csv("stok_gudang.csv", parse_dates=["tanggal"])
GUDANG = sorted(df["gudang"].unique())
PRODUK = sorted(df["produk"].unique())
```
Jika jumlah produk lebih dari 10, tambahkan warna pada `PALETTE`.

**Mengubah batas awal.** Atur `DEFAULT_MIN_STOCK` dan `DEFAULT_PRODUK` di bagian konfigurasi `app.py`.

---

## 🛠️ Teknologi

- [Python](https://www.python.org/)
- [Bokeh](https://docs.bokeh.org/) 3.x — Bokeh Server, widgets, glyphs, annotations
- [pandas](https://pandas.pydata.org/) dan [NumPy](https://numpy.org/) — pengolahan dan pembuatan data

Diuji pada Python 3.12 dengan Bokeh 3.10.2 (Chromium).

---

## 👥 Tim

| Nama | NIM |
|---|---|
| Roji Ihsan Azmi | 103012330225 |
| Irham Muhammad Hamzah | 103012330077 |
| Duta Murtadha | 103012300368 |
| Taura Muhammad Sanubari | 103012330280 |

---

## 📄 Catatan

Proyek ini dibuat untuk keperluan akademik (tugas mata kuliah Visualisasi Data). Seluruh data yang digunakan adalah **data sintetik** dan tidak merepresentasikan kondisi gudang sebenarnya.
