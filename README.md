# Perdagangan internasional Indonesia / Indonesia’s international trade

## Bahasa Indonesia

Riset ini menelaah komposisi perdagangan Indonesia dan hubungannya dengan PDB, investasi, pekerjaan, harga, dan neraca pembayaran selama **2020–2026**. Tanggal batas pengambilan data 3 Desember 2026. Data barang tahunan lengkap sampai 2025. Data 2026 mencakup barang hingga Oktober, neraca pembayaran dan PDB hingga triwulan III, serta ketenagakerjaan Agustus.

- [Artikel lengkap bahasa Indonesia](deliverables/Perdagangan_Internasional_Indonesia_ID.docx)
- [Presentasi bahasa Indonesia](deliverables/Perdagangan_Internasional_Indonesia_ID.pptx)
- [Artikel lengkap bahasa Inggris](deliverables/Indonesia_International_Trade_EN.docx)
- [Presentasi bahasa Inggris](deliverables/Indonesia_International_Trade_EN.pptx)

Pada 2025 surplus barang mencapai US$41,14 miliar. Pada Januari–Oktober 2026 surplus turun menjadi US$12,26 miliar dari US$35,92 miliar pada periode yang sama tahun 2025. Kontribusi ekspor neto barang dan jasa sekitar +0,74 poin pada pertumbuhan PDB riil 2025 dan −0,28 poin pada pertumbuhan triwulan III-2026 secara tahunan. Tanggal, unit, dan cakupan ditulis pada tabel sumber masing-masing. [BPS, perdagangan barang Oktober 2026](https://www.bps.go.id/id/pressrelease/2026/12/01/171219/ekspor-dan-impor-indonesia-oktober-2026-masing-masing-tercatat-usd27-83-miliar-dan-usd26-18-miliar.html) · [BPS, PDB 2025](https://www.bps.go.id/id/pressrelease/2026/02/05/2546/indonesia-s-economic-growth-in-2025-was-5-11-percent.html) · [BPS, PDB triwulan III-2026](https://cdn.gnfi.net/goodstats/uploads/publications/files/2026/11/11/pertumbuhan-ekonomi-indonesia-triwulan-iii-2026-H5FRMV9N7R.pdf)

Rujukan utama meliputi [publikasi ekspor BPS](https://www.bps.go.id/id/publication/2026/08/10/556d446e35c86054cb33739f/statistik-perdagangan-luar-negeri-indonesia-ekspor-2025.html), [publikasi impor BPS](https://www.bps.go.id/id/publication/2026/08/04/29900d4157c9ba7ad7fc72ea/statistik-perdagangan-luar-negeri-indonesia-impor-2025.html), [neraca pembayaran Bank Indonesia](https://www.bi.go.id/id/publikasi/laporan/Pages/NPI_Tw-III_2026.aspx), [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators), dan [OECD TiVA](https://www.oecd.org/en/publications/trade-in-value-added-country-notes_f5cbfae2-en/indonesia_68f2d487-en.html). [Daftar sumber asli](data/sources.json) mencantumkan penulis atau institusi, tanggal, judul, lokasi tabel, dan tautan.

Peringkat produk dan mitra membandingkan 2024 dengan 2025. Neraca jasa rinci memakai vintase BI November 2026 dengan tahun penuh 2023–2025. Data BI 2025 dan 2026 masih sementara sesuai penandaan sumber. Data PDB triwulan III-2026 sangat sementara. TiVA mengukur tahun 2022. Penelitian terdahulu membantu menjelaskan mekanisme, sementara statistik 2020–2026 terutama menggambarkan hasil yang teramati.

### Reproduksi tabel dan grafik

Jalankan perintah berikut dari akar repositori menggunakan Python 3.12 atau lebih baru. Skrip memakai salinan data yang dipertahankan di `data/inputs/`. Koneksi internet diperlukan saat memasang pustaka.

```sh
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/build_charts.py
python scripts/build_articles.py
```

`prepare_data.py` menghitung pangsa, peringkat, saldo, pertumbuhan, serta kontribusi. Grafik artikel tersimpan di `.research/build/charts/`. Untuk membangun ulang PowerPoint, gunakan Node.js dengan paket Artifact Tool dan helper presentasi yang tersedia di lingkungan Codex. Isi `RUNTIME_NODE_MODULES`, `PRESENTATION_SKILL_DIR`, dan `RUNTIME_PYTHON` dengan lokasi runtime yang aktif, lalu jalankan `node scripts/build_decks.mjs` pada folder keluaran yang kosong dari file PowerPoint dengan nama yang sama.

## English

This study examines Indonesia’s trade composition and its links to GDP, investment, employment, prices, and the balance of payments over **2020–2026**. The data cutoff is 3 December 2026. Full-year merchandise data run through 2025. The 2026 coverage reaches October for goods, the third quarter for GDP and the balance of payments, and August for the labour force survey.

- [Full article in English](deliverables/Indonesia_International_Trade_EN.docx)
- [PowerPoint in English](deliverables/Indonesia_International_Trade_EN.pptx)
- [Full article in Indonesian](deliverables/Perdagangan_Internasional_Indonesia_ID.docx)
- [PowerPoint in Indonesian](deliverables/Perdagangan_Internasional_Indonesia_ID.pptx)

The merchandise surplus was US$41.14 billion in 2025. It narrowed to US$12.26 billion in January–October 2026 from US$35.92 billion in the same months a year earlier. Net exports of goods and services contributed about +0.74 points to real GDP growth in 2025 and −0.28 points to year-on-year growth in Q3 2026. [BPS, October merchandise release](https://www.bps.go.id/id/pressrelease/2026/12/01/171219/ekspor-dan-impor-indonesia-oktober-2026-masing-masing-tercatat-usd27-83-miliar-dan-usd26-18-miliar.html) · [BPS, 2025 GDP](https://www.bps.go.id/id/pressrelease/2026/02/05/2546/indonesia-s-economic-growth-in-2025-was-5-11-percent.html) · [BPS, Q3 2026 GDP](https://cdn.gnfi.net/goodstats/uploads/publications/files/2026/11/11/pertumbuhan-ekonomi-indonesia-triwulan-iii-2026-H5FRMV9N7R.pdf)

[The source register](data/sources.json) links to official BPS, BI, World Bank, OECD and other releases, and to the original research by Amiti and Konings, Amiti and Davis, and Kis-Katos and Sparrow. Product and partner ranks compare 2024 and 2025. Services breakdowns use BI’s November 2026 vintage, with full-year observations from 2023 through 2025. The later BI and GDP observations are provisional as indicated in the source. TiVA estimates refer to 2022. Historical studies inform interpretation of the mechanisms. The 2020–2026 results primarily describe observed outcomes.

### Reproduce the tables and figures

Run the four Python commands in the Indonesian reproduction section from the repository root. The scripts use the pinned inputs under `data/inputs/`. The first builder validates and writes the derived CSVs. The second writes the bilingual figures. The third creates the editable Word articles. PowerPoint can be rebuilt in a Codex environment with the bundled Node.js Artifact Tool and presentation helpers. Set `RUNTIME_NODE_MODULES`, `PRESENTATION_SKILL_DIR`, and `RUNTIME_PYTHON` to those paths and run `node scripts/build_decks.mjs` with an empty PowerPoint output destination for these filenames.

## Data dan satuan / Data and units

| File | Isi / Contents |
| --- | --- |
| [annual_customs.csv](data/annual_customs.csv) | Barang 2020–2025, US$ juta FOB/CIF, laju pertumbuhan dalam %. Merchandise, US$ million FOB/CIF, growth in %. |
| [monthly_customs.csv](data/monthly_customs.csv) | Januari 2025–Oktober 2026, US$ juta. January–September 2025 use the February 2026 release. October 2025 onward uses the December 2026 release. |
| [ytd_customs.csv](data/ytd_customs.csv) | Januari–Oktober pada kedua tahun dari rilis 1 Desember. Matched ten-month totals from the 1 December release, US$ million. |
| [rankings.csv](data/rankings.csv) dan [rank_comparison.csv](data/rank_comparison.csv) | Nilai US$, berat kg, pangsa %, dan peringkat HS, mitra, serta provinsi. Values in US$, weights in kg, shares in %, and ranks. [Cakupan / Coverage checks](data/rank_coverage.csv) record residuals against national totals. |
| [import_use.csv](data/import_use.csv) | Bahan baku/penolong, modal, dan konsumsi, US$ juta dan %. Intermediate, capital, and consumer goods, US$ million and %. |
| [gdp_summary.csv](data/gdp_summary.csv) | Rasio % terhadap PDB, level riil triliun rupiah harga 2010, dan kontribusi poin persentase. GDP ratios, real IDR trillions at 2010 prices, and percentage-point contributions. |
| [external_accounts.csv](data/external_accounts.csv) dan [services_breakdown.csv](data/services_breakdown.csv) | Neraca pembayaran BI, US$ juta kecuali rasio transaksi berjalan. BI balance of payments in US$ million except the current account ratio. |
| [wdi_catalog.csv](data/wdi_catalog.csv) | Definisi dan URL API per indikator. Series names and indicator-specific API endpoints. |
| [selected_observations.csv](data/inputs/selected_observations.csv) | Indikator tenaga kerja, investasi, energi, mineral, dan nilai tambah dengan satuan serta lokasi sumber. Labour, investment, energy, mineral, and value-added observations with unit and source locator. |

Rumus utama dan batas perbandingan dijelaskan di kedua artikel. Untuk memeriksa atau mengunduh publikasi mentah, buka URL dalam daftar sumber dan pilih tautan unduhan resmi di halaman penerbit. Formulae and comparability limits appear in the articles. To retrieve the raw publications, follow the link in the source register and use the issuer’s official download link.

Foto sampul / Cover photograph by Niels Johannes, 2006. [Wikimedia Commons source](https://commons.wikimedia.org/wiki/File:Tanjung_Priok_container_terminal_2006.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The photograph is cropped in the presentations.
