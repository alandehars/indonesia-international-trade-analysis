# Perdagangan internasional Indonesia / Indonesia’s international trade

## V3 · Dampak ekonomi dan strategi ekspor / Economic impact and export strategy

Batas data V3 adalah **10 Desember 2026 WIB**. Peringkat dan data mitra memakai tahun penuh 2025. Barang 2026 mencakup Januari–Oktober, PDB dan neraca pembayaran mencapai Q3, dan TiVA edisi 2026 mencapai tahun referensi 2024. The V3 cutoff is **10 December 2026 WIB**. Rankings use full-year 2025. Matched 2026 merchandise data run through October and GDP and BI through Q3. TiVA has observations through 2024.

| Bahasa / Language | Artikel / Article | Presentasi / Presentation |
| --- | --- | --- |
| Indonesia | [Artikel V3](deliverables/Perdagangan_Internasional_Indonesia_ID_V3.docx) | [PowerPoint V3](deliverables/Perdagangan_Internasional_Indonesia_ID_V3.pptx) |
| English | [V3 article](deliverables/Indonesia_International_Trade_EN_V3.docx) | [V3 PowerPoint](deliverables/Indonesia_International_Trade_EN_V3.pptx) |

V3 menyaring 13 produk di 15 pasar (195 pasangan), mengulas akses untuk 17 pasangan dan menguji konsentrasi lima kelompok input impor. Peringkat dalam kelompok keputusan memakai tiga set bobot. V3 screens 13 products across 15 markets (195 combinations), reviews access in 17 cases and measures concentration for five strategic imports. Rankings within each decision are tested under three sets of weights. [Matriks keputusan / Decision matrix](data/v3/market_decisions.csv).

### Perubahan V2 ke V3 / V2 to V3 changes

Pembanding / Baseline [V2 `41d0064`](https://github.com/alandehars/indonesia-international-trade-analysis/commit/41d00643aa6ef758546e32c32afe0b5464275804). Empat file V2 dipertahankan. The four V2 files are retained.

| Cakupan / Topic | Bukti V2 / V2 evidence | Temuan V3 dan implikasi / V3 result and implication |
| --- | --- | --- |
| Barang dan PDB / Goods and GDP | Surplus BPS US$41,14 miliar pada 2025 dan US$12,26 miliar Januari–Oktober 2026. Ekspor neto triwulan III 2025 +2,15 pp dan 2026 −0,28 pp. / BPS surplus US$41.14bn in 2025 and US$12.26bn January–October 2026. Q3 net exports +2.15 pp in 2025 and −0.28 pp in 2026. | Audit mengonfirmasi angka dasar. Surplus padanan turun US$23,66 miliar. Konsumsi dan investasi tetap menjelaskan bagian penting dari pertumbuhan Q3 2026 ketika ekspor neto mengurangi pertumbuhan. / The baseline reconciles. The matched surplus narrowed US$23.66bn. Consumption and fixed investment supported Q3 2026 growth as net exports subtracted. [Audit CSV](data/v3/audit_v2.csv). |
| Akun eksternal / External accounts | Jasa dan transaksi berjalan BI sampai triwulan III 2026. / BI services and current account through Q3 2026. | Konteks dampak diperluas melalui perdagangan jasa, pendapatan, harga, dan penggunaan impor. Defisit jasa 2025 US$20,20 miliar dan defisit transaksi berjalan Q3 2026 US$2,02 miliar. / The extended analysis connects services, income, prices and imported inputs. The 2025 services deficit was US$20.20bn and the Q3 2026 current-account deficit US$2.02bn. [BI NPI, Tabel 1–4](https://www.bi.go.id/id/publikasi/laporan/Documents/NPI_Tw-III_2026.pdf#page=33). |
| Nilai tambah / Value added | TiVA edisi 2025 untuk 2022, kandungan asing sekitar 12%. / 2025 TiVA edition, 2022 foreign content about 12%. | Untuk 2022, nilai berubah dari 12,26% menjadi 11,30% antar-edisi. Edisi baru mencatat 10,62% pada 2024 dan 20,19% nilai tambah domestik terkait permintaan akhir luar negeri. / The same 2022 year was revised from 12.26% to 11.30%. The 2026 edition gives 10.62% in 2024 and 20.19% of all domestic value added tied to foreign final demand. [OECD country note](https://www.oecd.org/en/publications/trade-in-value-added-country-notes_f5cbfae2-en/indonesia_68f2d487-en.html) · [TiVA CSV](data/v3/tiva.csv). |
| Pekerjaan dan investasi / Labour and investment | Sakernas, skala alas kaki, studi historis, dan realisasi investasi hilir 2025. / Labour force survey, footwear capacity, historical studies and 2025 downstream investment. | Tambahan bukti produksi kopi, kakao dan udang serta realisasi hilirisasi Jan–Sep 2026 Rp480,0 triliun. PDB, upah, investasi dan kapasitas memakai satuan serta konsep yang berbeda. / Coffee, cocoa and shrimp capacity and Rp480.0tn of Jan–Sep 2026 downstream investment add context for GDP, wages and exposure. [BKPM](https://www.bkpm.go.id/id/info/siaran-pers/dua-tahun-pemerintahan-presiden-prabowo-investasi-tembus-rp3-923-2-triliun-dan-serap-5-49-juta-tenaga-kerja) · [Catatan observasi / Observation records](data/v3/impact_observations.json). |
| Strategi pasar / Market strategy | Peringkat barang, mitra, dan konteks perjanjian. / Product and partner rankings and agreement context. | Matriks per HS6 menambah pertumbuhan impor, pemasok pesaing dan uji cermin FOB. Kanada menerapkan CICEPA mulai 1 Desember 2026 dan Britania Raya menangguhkan preferensi alas kaki Indonesia sejak 1 Januari 2026. / The HS6 matrix adds import growth, competing origins and mirror checks. CICEPA took effect on 1 December 2026 and the UK’s footwear preference suspension on 1 January 2026. [CBSA](https://www.cbsa-asfc.gc.ca/publications/cn-ad/cn26-31-eng.html) · [UK DCTS](https://www.gov.uk/government/publications/developing-countries-trading-scheme-dcts-goods-graduation-notice/developing-countries-trading-scheme-dcts-goods-graduation-from-1-january-2026-to-31-december-2028). |

### Reproduksi V3 / Rebuild V3

Siapkan Python dengan `requirements.txt`. Jalankan dari akar repositori. Tetapkan `TRADE_OUTPUT_DIR` ke direktori absolut baru untuk pemeriksaan hasil. Prepare Python with `requirements.txt`. Run from the repository root and set `TRADE_OUTPUT_DIR` to a fresh absolute directory for review.

```sh
python scripts/prepare_data.py
python scripts/v3/analyze.py
python scripts/v3/build_articles.py
```

Untuk PowerPoint, siapkan tiga variabel runtime pada petunjuk V2 di bawah. Tetapkan `TRADE_EDITION=v3` dan jalankan `node scripts/build_decks.mjs`. Tujuh grafik di setiap PowerPoint menggunakan lembar data tertanam. For PowerPoint, configure the three runtime variables in the V2 instructions below, set `TRADE_EDITION=v3` and run `node scripts/build_decks.mjs`. Each deck contains seven editable charts with embedded data.

- [Data dan metode V3 / V3 data and methods](data/v3/README.md)
- [Daftar sumber tambahan / Additional source register](data/v3/sources.json)
- [Parameter dan hash tangkapan sumber / Source query parameters and response hashes](data/v3/retrieval.json)

## Bahasa Indonesia · V2

Riset ini menelaah komposisi perdagangan Indonesia dan hubungannya dengan PDB, investasi, pekerjaan, harga, dan neraca pembayaran selama **2020–2026**. Edisi revisi memakai batas data **8 Desember 2026**. Data barang tahun penuh tersedia sampai 2025. Data 2026 mencakup perdagangan barang hingga Oktober, PDB, neraca pembayaran, dan indeks harga perdagangan hingga triwulan III, serta Sakernas Agustus.

- [Artikel lengkap bahasa Indonesia](deliverables/Perdagangan_Internasional_Indonesia_ID.docx)
- [Presentasi bahasa Indonesia](deliverables/Perdagangan_Internasional_Indonesia_ID.pptx)
- [Artikel lengkap bahasa Inggris](deliverables/Indonesia_International_Trade_EN.docx)
- [Presentasi bahasa Inggris](deliverables/Indonesia_International_Trade_EN.pptx)

Pada 2025 surplus barang mencapai US$41,14 miliar. Pada Januari–Oktober 2026 surplus turun menjadi US$12,26 miliar dari US$35,92 miliar pada periode yang sama tahun 2025. Kontribusi ekspor neto barang dan jasa pada pertumbuhan PDB riil tercatat +0,74 poin persentase untuk tahun penuh 2025. Pada triwulan III secara tahunan, kontribusi ekspor neto berubah dari +2,15 poin pada 2025 menjadi −0,28 poin pada 2026. [BPS, perdagangan barang Oktober 2026](https://www.bps.go.id/id/pressrelease/2026/12/01/171219/ekspor-dan-impor-indonesia-oktober-2026-masing-masing-tercatat-usd27-83-miliar-dan-usd26-18-miliar.html) · [BPS, PDB 2025](https://www.bps.go.id/id/pressrelease/2026/02/05/2546/indonesia-s-economic-growth-in-2025-was-5-11-percent.html) · [BPS, PDB triwulan III 2025](https://www.bps.go.id/id/pressrelease/2025/11/05/2478/ekonomi-indonesia-triwulan-iii-2025-tumbuh.html) · [BPS, PDB triwulan III 2026](https://www.bps.go.id/id/pressrelease/2026/11/05/169700/ekonomi-indonesia-triwulan-iii-2026-tumbuh-5-47-persen-y-on-y.html)

Rujukan utama meliputi [publikasi ekspor BPS](https://www.bps.go.id/id/publication/2026/08/10/556d446e35c86054cb33739f/statistik-perdagangan-luar-negeri-indonesia-ekspor-2025.html), [publikasi impor BPS](https://www.bps.go.id/id/publication/2026/08/04/29900d4157c9ba7ad7fc72ea/statistik-perdagangan-luar-negeri-indonesia-impor-2025.html), [neraca pembayaran Bank Indonesia](https://www.bi.go.id/id/publikasi/laporan/Pages/NPI_Tw-III_2026.aspx), [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators), dan [OECD TiVA](https://www.oecd.org/en/publications/trade-in-value-added-country-notes_f5cbfae2-en/indonesia_68f2d487-en.html). [Daftar sumber asli](data/sources.json) mencantumkan penulis atau institusi, tanggal, judul, lokasi tabel, dan tautan.

Peringkat produk dan mitra membandingkan 2024 dengan 2025. Neraca jasa mencakup tahun penuh 2020–2025 dan triwulan I–III 2026. BI menandai 2025 serta triwulan I–II 2026 sebagai sementara dan triwulan III 2026 sebagai sangat sementara. Rilis PDB triwulan III 2026 juga dapat direvisi. TiVA mengukur tahun 2022. Statistik 2020–2026 terutama menggambarkan hasil yang teramati, sedangkan estimasi dari penelitian historis berlaku untuk periode dan sampel masing-masing.

### Reproduksi tabel dan grafik

Jalankan perintah berikut dari akar repositori menggunakan Python 3.12 atau lebih baru. Skrip memakai salinan data yang dipertahankan di `data/inputs/`. Koneksi internet diperlukan saat memasang pustaka.

```sh
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/build_charts.py
python scripts/build_articles.py
```

`prepare_data.py` menghitung pangsa, peringkat, perubahan tahunan, dan kontribusi ekspor neto. Skrip juga memeriksa rekonsiliasi saldo serta menghasilkan tabel uji silang. Grafik artikel tersimpan di `.research/build/charts/`. Untuk PowerPoint, gunakan Node.js dengan Artifact Tool dan helper presentasi di lingkungan Codex. Isi `RUNTIME_NODE_MODULES`, `PRESENTATION_SKILL_DIR`, dan `RUNTIME_PYTHON` dengan lokasi runtime yang aktif, lalu jalankan `node scripts/build_decks.mjs`. Tetapkan `TRADE_OUTPUT_DIR` ke direktori keluaran absolut yang masih kosong untuk membangun versi baru tanpa menimpa file yang telah diverifikasi.

## English · V2

This study examines Indonesia’s trade composition and its links to GDP, investment, employment, prices, and the balance of payments over **2020–2026**. The revised edition uses a data cutoff of **8 December 2026**. Full-year merchandise data run through 2025. The 2026 coverage reaches October for goods, the third quarter for GDP, the balance of payments and trade price indices, and August for the labour force survey.

- [Full article in English](deliverables/Indonesia_International_Trade_EN.docx)
- [PowerPoint in English](deliverables/Indonesia_International_Trade_EN.pptx)
- [Full article in Indonesian](deliverables/Perdagangan_Internasional_Indonesia_ID.docx)
- [PowerPoint in Indonesian](deliverables/Perdagangan_Internasional_Indonesia_ID.pptx)

The merchandise surplus was US$41.14 billion in 2025. It narrowed to US$12.26 billion in January–October 2026 from US$35.92 billion in the same months a year earlier. Net exports of goods and services added 0.74 percentage points to full-year real GDP growth in 2025. For year-on-year third-quarter growth, their contribution moved from +2.15 points in 2025 to −0.28 points in 2026. [BPS, October merchandise release](https://www.bps.go.id/id/pressrelease/2026/12/01/171219/ekspor-dan-impor-indonesia-oktober-2026-masing-masing-tercatat-usd27-83-miliar-dan-usd26-18-miliar.html) · [BPS, 2025 GDP](https://www.bps.go.id/id/pressrelease/2026/02/05/2546/indonesia-s-economic-growth-in-2025-was-5-11-percent.html) · [BPS, Q3 2025 GDP](https://www.bps.go.id/id/pressrelease/2025/11/05/2478/ekonomi-indonesia-triwulan-iii-2025-tumbuh.html) · [BPS, Q3 2026 GDP](https://www.bps.go.id/id/pressrelease/2026/11/05/169700/ekonomi-indonesia-triwulan-iii-2026-tumbuh-5-47-persen-y-on-y.html)

The source register links to the original statistics and research. Product and partner ranks compare 2024 and 2025. The selected services series covers full years 2020–2025 and Q1–Q3 2026. BI marks 2025 and Q1–Q2 2026 as provisional, and Q3 2026 as very provisional. The Q3 2026 GDP figures are also subject to revision. TiVA refers to 2022. The 2020–2026 results are primarily descriptive. [Source register](data/sources.json)

### Reproduce the tables and figures

Run the Python commands in the Indonesian reproduction section from the repository root. The builders validate the pinned inputs, write the derived CSVs and generate the figures and editable Word articles. To rebuild PowerPoint with the Codex runtime, set `RUNTIME_NODE_MODULES`, `PRESENTATION_SKILL_DIR`, and `RUNTIME_PYTHON`, then run `node scripts/build_decks.mjs`. Set `TRADE_OUTPUT_DIR` to an empty absolute directory to stage a new edition.

## Audit perubahan V2 / V2 revision audit

Perbandingan memakai V1 pada commit [`2ce432b`](https://github.com/alandehars/indonesia-international-trade-analysis/commit/2ce432b7ffad13f0ab61862190873dba81832d2e). The table records the baseline, revised evidence, and implications. Satuan dan lokasi tabel asli tersedia dalam [daftar sumber](data/sources.json).

| Bagian / Section | V1 | V2 dan dampak / V2 and implication |
| --- | --- | --- |
| Barang tahunan dan Januari–Oktober / Annual and year-to-date merchandise | US$41,14 miliar pada 2025 dan US$12,26 miliar pada Januari–Oktober 2026 / US$41.14bn and US$12.26bn, respectively | Tabel 6 tahunan dan Tabel 10 BRS 1 Desember mengonfirmasi angka itu. Dalam perbandingan Januari–Oktober yang seperiode, US$11,95 miliar dari penyusutan surplus berasal dari migas dan US$11,71 miliar dari nonmigas. / The two BPS tables reconcile. Oil and gas contributed US$11.95bn of the narrowing, and other merchandise US$11.71bn. [BPS, impor 2025](https://www.bps.go.id/id/publication/2026/08/04/29900d4157c9ba7ad7fc72ea/statistik-perdagangan-luar-negeri-indonesia-impor-2025.html) · [BPS, BRS Oktober 2026](https://www.bps.go.id/id/pressrelease/2026/12/01/171219/ekspor-dan-impor-indonesia-oktober-2026-masing-masing-tercatat-usd27-83-miliar-dan-usd26-18-miliar.html) |
| PDB 2020–2021 / GDP in 2020–2021 | Level 2020 memakai WDI, kontribusi 2021 kosong / The 2020 levels came from WDI, with no contribution for 2021 | Level 2020 kini dari BPS. Kecocokan level riil 2021 pada kedua edisi memungkinkan penghitungan +3,50 poin ekspor dan −3,91 poin impor, atau −0,41 poin neto. / The 2021 real levels agree across BPS editions. The resulting contribution is −0.41 percentage points despite the rebound in customs exports. [BPS, PDB 2020–2024](https://www.bps.go.id/id/publication/2025/05/28/2a1c585ebbd574dd91afed67/produk-domestik-bruto-indonesia-menurut-pengeluaran--2020-2024.html) · [BPS, PDB 2021–2025](https://www.bps.go.id/id/publication/2026/05/29/886e884e5eae75d0ca7a438b/produk-domestik-bruto-indonesia-menurut-pengeluaran-2021-2025.html) |
| Slide dan narasi PDB triwulanan / Quarterly GDP slide and text | Grafik membandingkan +0,74 poin tahun penuh 2025 dengan −0,28 poin triwulan III 2026. Rilis triwulan III 2026 ditautkan ke salinan. / The chart juxtaposed full-year 2025 and Q3 2026, with a mirrored Q3 release. | Grafik memakai +2,15 poin triwulan III 2025 dan −0,28 poin triwulan III 2026, masing-masing terhadap triwulan III tahun sebelumnya. Tautan menuju BPS. / The change in contribution now compares the same quarter in the official releases. [BPS, Q3 2025](https://www.bps.go.id/id/pressrelease/2025/11/05/2478/ekonomi-indonesia-triwulan-iii-2025-tumbuh.html) · [BPS, Q3 2026](https://www.bps.go.id/id/pressrelease/2026/11/05/169700/ekonomi-indonesia-triwulan-iii-2026-tumbuh-5-47-persen-y-on-y.html) |
| Seri BI dan jasa TIK / BI series and ICT services | Cakupan tahunan 2023–2025. Defisit TIK triwulan II 2026 US$893 juta. / 2023–2025 annual coverage. Q2 2026 ICT deficit US$893m. | Seri tahunan dimulai pada 2020. Debit TIK triwulan II diperbaiki dari US$1.945 juta ke US$1.678 juta, sehingga defisitnya US$626 juta. Koreksi kredit dan debit triwulan I serta pembulatan tahunan ikut dicatat pada CSV. / The corrected Q2 deficit is US$267m smaller. The CSV also records corrections to Q1 ICT credits and debits and to three annual components of travel and transport. [BI, SEKI V.3](https://www.bi.go.id/SEKI/tabel/TABEL5_3.pdf#page=1) · [BI, NPI Tabel 3](https://www.bi.go.id/id/publikasi/laporan/Documents/NPI_Tw-III_2026.pdf#page=35) |
| Peringkat produk dan mitra / Product and partner ranks | Peringkat BPS / BPS ranks | Uji silang Comtrade menghasilkan urutan yang sama untuk keempat daftar sepuluh besar 2025. Nilai nasional, HS 71, dan Thailand memiliki selisih yang dicatat pada lampiran. / The four 2025 top-ten ranks agree. The comparison records value differences, with BPS supplying the headline series and denominators. [CSV uji silang / Cross-check CSV](data/comtrade_crosscheck.csv) |
| Sawit, energi, dan alas kaki / Palm oil, energy and footwear | Pemanfaatan biodiesel 14,2 juta kL, dengan studi kasus terutama berbasis perdagangan. / Biodiesel use of 14.2m kL and cases based mainly on trade records. | Laporan EBTKE mencatat 14,94 juta kL, berstatus belum diaudit. BPS menambah pangsa areal perkebunan rakyat, indeks harga 2026, serta jumlah pekerja KBLI 15 dalam industri menengah dan besar. / These data add domestic production, prices, and employment context to the merchandise figures. [EBTKE, Tabel 3.16](https://www.esdm.go.id/assets/media/content/content-laporan-kinerja-ditjen-ebtke-tahun-2025.pdf#page=86) · [BPS, survei manufaktur](https://www.bps.go.id/id/publication/2026/09/30/79895164aa1ba45b89a9c16c/statistik-industri-manufaktur-indonesia-2024.html) |
| Bukti dampak / Evidence on economic effects | Bukti produktivitas, upah, dan kemiskinan dari tiga penelitian historis. / Three historical studies on productivity, wages and poverty. | Agustina menambah bukti paparan impor di 430 kabupaten dan kota. Amiti–Cameron mengestimasi kesenjangan upah keterampilan di manufaktur. Kee–Xie membedakan kenaikan rasio nilai tambah domestik dari biaya efisiensi dalam model kebijakan nikel 2014. / The added studies identify distinct historical mechanisms, with sample and design stated in both articles. [Agustina](https://journal.uii.ac.id/JEP/article/download/10243/8627/24475) · [Amiti dan Cameron](https://doi.org/10.1016/j.jinteco.2012.01.009) · [Kee dan Xie](https://doi.org/10.1596/1813-9450-11249) |

## Data dan satuan / Data and units

| File | Isi / Contents |
| --- | --- |
| [annual_customs.csv](data/annual_customs.csv) | Barang 2020–2025, US$ juta FOB/CIF, laju pertumbuhan dalam %. Merchandise, US$ million FOB/CIF, growth in %. |
| [monthly_customs.csv](data/monthly_customs.csv) | Januari 2025–Oktober 2026, US$ juta. January–September 2025 use the February 2026 release. October 2025 onward uses the December 2026 release. |
| [ytd_customs.csv](data/ytd_customs.csv) | Januari–Oktober pada kedua tahun dari rilis 1 Desember. Matched ten-month totals from the 1 December release, US$ million. |
| [rankings.csv](data/rankings.csv) dan [rank_comparison.csv](data/rank_comparison.csv) | Nilai US$, berat kg, pangsa %, dan peringkat HS, mitra, serta provinsi. Values in US$, weights in kg, shares in %, and ranks. [Cakupan / Coverage checks](data/rank_coverage.csv) record residuals against national totals. |
| [comtrade_crosscheck.csv](data/comtrade_crosscheck.csv) | Selisih nilai BPS dan UN Comtrade dalam US$ dan persen terhadap BPS, serta kecocokan peringkat. BPS and UN Comtrade value and rank comparisons for 2025. |
| [import_use.csv](data/import_use.csv) | Bahan baku/penolong, modal, dan konsumsi, US$ juta dan %. Intermediate, capital, and consumer goods, US$ million and %. |
| [gdp_summary.csv](data/gdp_summary.csv) | Rasio % terhadap PDB, level riil triliun rupiah harga 2010, dan kontribusi poin persentase. GDP ratios, real IDR trillions at 2010 prices, and percentage-point contributions. |
| [official_contributions.csv](data/official_contributions.csv) | Kontribusi 2025 tahunan dan triwulan III 2025–2026 secara tahunan, berdasarkan Tabel 5 BRS PDB. Full-year 2025 and matched Q3 year-on-year contributions, from Table 5 of the GDP releases. |
| [external_accounts.csv](data/external_accounts.csv) dan [services_breakdown.csv](data/services_breakdown.csv) | Neraca pembayaran BI, US$ juta kecuali rasio transaksi berjalan. BI balance of payments in US$ million except the current account ratio. |
| [wdi_catalog.csv](data/wdi_catalog.csv) | Definisi dan URL API per indikator. Series names and indicator-specific API endpoints. |
| [selected_observations.csv](data/inputs/selected_observations.csv) | Indikator tenaga kerja, investasi, energi, mineral, dan nilai tambah dengan satuan serta lokasi sumber. Labour, investment, energy, mineral, and value-added observations with unit and source locator. |

Rumus utama dan batas perbandingan dijelaskan di kedua artikel. Untuk memeriksa atau mengunduh publikasi mentah, buka URL dalam daftar sumber dan pilih tautan unduhan resmi di halaman penerbit. Formulae and comparability limits appear in the articles. To retrieve the raw publications, follow the link in the source register and use the issuer’s official download link.

Foto sampul / Cover photograph by Niels Johannes, 2006. [Wikimedia Commons source](https://commons.wikimedia.org/wiki/File:Tanjung_Priok_container_terminal_2006.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The photograph is cropped in the presentations.
