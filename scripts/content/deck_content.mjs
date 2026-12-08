const chapters = {
  "27": ["Bahan bakar mineral", "Mineral fuels"],
  "15": ["Lemak dan minyak", "Animal or vegetable fats and oils"],
  "72": ["Besi dan baja", "Iron and steel"],
  "85": ["Mesin dan perlengkapan listrik", "Electrical machinery"],
  "87": ["Kendaraan dan suku cadang", "Vehicles and parts"],
  "71": ["Logam dan batu mulia", "Precious metals and stones"],
  "75": ["Nikel dan barang daripadanya", "Nickel and articles thereof"],
  "38": ["Aneka produk kimia", "Miscellaneous chemical products"],
  "84": ["Mesin dan alat mekanik", "Mechanical machinery"],
  "64": ["Alas kaki", "Footwear"],
  "39": ["Plastik dan barang daripadanya", "Plastics and articles thereof"],
  "29": ["Bahan kimia organik", "Organic chemicals"],
  "90": ["Instrumen optik dan pengukuran", "Optical and measuring instruments"],
};
const partners = {
  China: ["Tiongkok", "China"], "United States": ["Amerika Serikat", "United States"],
  Japan: ["Jepang", "Japan"], Singapore: ["Singapura", "Singapore"],
  Philippines: ["Filipina", "Philippines"], "Korea, Republic Of": ["Korea Selatan", "South Korea"],
  "Viet Nam": ["Vietnam", "Viet Nam"], Netherlands: ["Belanda", "Netherlands"],
};
const provinces = {
  "Jawa Barat": "West Java", "Jawa Timur": "East Java", "Kepulauan Riau": "Riau Islands",
  "Sulawesi Tengah": "Central Sulawesi", "Kalimantan Timur": "East Kalimantan",
};

export function deckContent(lang, data) {
  const L = (id, en) => lang === "id" ? id : en;
  const N = (v, digits = 2) => new Intl.NumberFormat(L("id-ID", "en-GB"), {
    minimumFractionDigits: digits, maximumFractionDigits: digits,
  }).format(v).replace("-", "−");
  const B = (v, digits = 2) => N(v / 1000, digits);
  const U = L("US$ miliar", "US$ billion");
  const R = (scope, flow) => data.comparisons.filter(r => r.scope === scope && r.flow === flow);
  const obs = (id, period) => data.observations.find(r => r.id === id && r.period === period)?.value;
  const A = data.annual.at(-1);
  const Y = data.ytd;
  const M = data.monthly.at(-1);
  const q3 = data.bop.at(-1);
  const cash25 = data.bop.find(r => r.period === "2025");
  const annualServices = data.services.filter(r => r.period.length === 4);
  const q3Contributions = data.official_contributions.filter(r => r.period.endsWith("Q3"));
  const netQ3 = q3Contributions.at(-1).net_exports_pp;
  const GDP = data.gdp.at(-1);
  const series = (rows, field) => rows.map(r => r[field] / 1000);
  const topThreeShare = (scope, flow) => R(scope, flow).slice(0, 3).reduce((n, r) => n + r.share_of_flow_pct, 0);
  const group = (h, s, src, footer, cue, details) => ({ h, s, src, footer, cue, ...details });
  const call = (value, copy, accent = false) => ({ value, copy, accent });
  const table = (values, widths, size = 15) => ({ kind: "table", values, widths, size });
  const chart = (type, categories, values, opts = {}) => ({ kind: "chart", type, categories, values, ...opts });
  const set = (name, values, color) => ({ name, values, color });
  const paragraphs = (panels) => ({ kind: "panels", panels });
  const ranking = (scope, flow) => {
    const rows = R(scope, flow).slice(0, 10);
    const name = row => scope === "hs2"
      ? row.code + "  " + (chapters[row.code]?.[lang === "id" ? 0 : 1] ?? row.label)
      : partners[row.label]?.[lang === "id" ? 0 : 1] ?? row.label;
    const fields = ["No.", L("Bab HS / mitra", "HS chapter / partner"),
      L("Nilai 2025", "2025 value"), L("Pangsa", "Share"), L("Peringkat 2024", "2024 rank")];
    return table([fields, ...rows.map(r => [r.rank, name(r), N(r.value_usd / 1e9),
      N(r.share_of_flow_pct, 1) + "%", r.rank_2024])], [65, 400, 120, 105, 150], 14.5);
  };
  const comp = (label, rows) => table([[label, "2024", "2025"], ...rows], [402, 181, 181], 16);
  const oils = [
    [L("Impor migas", "Oil and gas imports") + " (" + U + ")", B(data.annual.at(-2).imports_oil), B(A.imports_oil)],
    [L("Berat minyak mentah (juta ton)", "Crude oil weight (million tonnes)"),
      N(obs("crude_import_weight", "2024")), N(obs("crude_import_weight", "2025"))],
    [L("Nilai unit minyak mentah (US$/ton)", "Crude oil unit value (US$/tonne)"),
      N(obs("crude_import_value", "2024") / obs("crude_import_weight", "2024"), 0),
      N(obs("crude_import_value", "2025") / obs("crude_import_weight", "2025"), 0)],
  ];
  const palm = (year) => data.ranks.filter(r => r.scope === "hs6" && r.year === year)
    .reduce((arr, r) => [arr[0] + r.value_usd, arr[1] + r.weight_kg], [0, 0]);
  const palm24 = palm("2024");
  const palm25 = palm("2025");
  const shoe = data.ranks.filter(r => r.scope === "hs2" && r.flow === "X" && r.code === "64")
    .sort((a, b) => a.year.localeCompare(b.year));
  const material = data.import_use.filter(r => ["2024", "2025", "2025-01/10", "2026-01/10"].includes(r.period));
  const part = ([v, w], field) => field === "value" ? N(v / 1e9) : field === "weight" ? N(w / 1e9) : N(v / w * 1000, 0);
  const slides = [
    { kind: "cover", h: L("Perdagangan\ninternasional\nIndonesia", "Indonesia’s\ninternational\ntrade"),
      s: L("Dampak terhadap perekonomian nasional", "Its impact on the national economy"),
      src: ["PHOTO"], cue: L("Mulai dari perbedaan antara surplus barang dan manfaat yang bertahan di dalam negeri.",
        "Open with the distinction between the merchandise surplus and the income trade creates in Indonesia.") },
    group(L("Surplus barang 2026 menyusut", "The merchandise surplus narrowed in 2026"),
      L("Perdagangan barang hingga Oktober, PDB dan transaksi berjalan triwulan III",
        "Goods through October, GDP and the current account through Q3"), ["BPS_M6", "BPS_OCT", "GDP_Q3", "BI_BOP"],
      L("BPS, Statistik Impor 2025 dan BRS Oktober 2026. BI, NPI Triwulan III 2026",
        "BPS, 2025 Import Statistics and October 2026 release. BI, Q3 2026 Balance of Payments"),
      L("Bandingkan Januari–Oktober dengan bulan yang sama. Buka pembahasan PDB dengan ukuran riil yang terpisah.",
        "Compare the same ten months. Use the subsequent real GDP slides to explain why the customs gap gives a different signal."),
      { kind: "metrics", items: [
        call("US$" + B(Y[1].balance) + L(" miliar", "bn"),
          L("Surplus Januari–Oktober 2026. Pada Januari–Oktober 2025, surplus mencapai US$35,92 miliar.",
            "January–October 2026 surplus. The same months in 2025 recorded US$35.92bn.")),
        call(N(obs("gdp_growth_yoy", "2026Q3")) + "%",
          L("Pertumbuhan PDB riil triwulan III 2026 secara tahunan.", "Year-on-year real GDP growth in Q3 2026.")),
        call("−US$" + B(-q3.current_account_usd_m) + L(" miliar", "bn"),
          L("Transaksi berjalan triwulan III 2026, setara −0,5% PDB.", "Q3 2026 current account balance, equivalent to −0.5% of GDP."), true),
      ] }),
    group(L("Ekspor memuncak pada 2022", "Merchandise exports peaked in 2022"),
      L("Arus perdagangan barang tahunan, US$ miliar", "Annual merchandise trade flows, US$ billion"),
      ["BPS_M6", "WDI", "CMO"], L("BPS, Statistik Impor 2025, Tabel 6. World Bank, WDI dan Commodity Markets Outlook April 2022",
        "BPS, 2025 Import Statistics, Table 6. World Bank WDI and April 2022 Commodity Markets Outlook"),
      L("World Bank mencatat guncangan energi 2022. Pada 2023, indeks volume ekspor naik sementara indeks nilai unit turun.",
        "The World Bank documented a global energy shock in 2022. In 2023, the export volume index rose while the unit value index fell."),
      { ...chart("line", data.annual.map(r => r.year), [
        set(L("Ekspor FOB", "Exports FOB"), series(data.annual, "exports"), "teal"),
        set(L("Impor CIF", "Imports CIF"), series(data.annual, "imports"), "navy")], { max: 350, unit: U }),
      items: [call("US$" + B(data.annual[2].exports) + L(" miliar", "bn"),
        L("Nilai ekspor 2022. Nilai ekspor 2025 masih di bawah puncak ini.",
          "2022 exports. The 2025 total remained below this peak."))] }),
    group(L("Nonmigas mengangkat surplus 2025", "Non-oil and gas trade lifted the 2025 surplus"),
      L("Saldo barang menurut sektor, US$ miliar", "Merchandise balances by sector, US$ billion"), ["BPS_M6"],
      L("BPS, Statistik Impor 2025, Tabel 6", "BPS, 2025 Import Statistics, Table 6"),
      L("Tunjukkan bahwa surplus nasional merupakan gabungan dua saldo dengan arah berbeda.",
        "Explain how the two sector balances combine into the national total."),
      { ...chart("bar", ["2024", "2025"], [
        set(L("Nonmigas", "Non-oil and gas"), series(data.annual.slice(-2), "balance_non_oil"), "teal"),
        set(L("Migas", "Oil and gas"), series(data.annual.slice(-2), "balance_oil"), "rust")],
      { min: -40, max: 80, major: 20, unit: U }), items: [
        call("US$" + B(A.balance) + L(" miliar", "bn"), L("Surplus barang 2025. Defisit migas mencapai US$19,95 miliar.", "2025 merchandise surplus. The oil and gas deficit was US$19.95bn.")),
      ] }),
    group(L("Impor mendekati ekspor pada Oktober", "Imports closed in on exports in October"),
      L("Arus bulanan Oktober 2025–Oktober 2026, US$ miliar", "Monthly flows from October 2025 to October 2026, US$ billion"),
      ["BPS_OCT"], L("BPS, Perkembangan Ekspor dan Impor Oktober 2026, Tabel 10", "BPS, October 2026 Export and Import Release, Table 10"),
      L("Mei dan Juni 2026 mencatat defisit. Oktober menunjukkan surplus yang lebih kecil daripada September.",
        "May and June posted deficits. October still posted a surplus, although it was smaller than September’s."),
      { ...chart("line", data.monthly.slice(-13).map(r => r.period.slice(5) + "/" + r.period.slice(2, 4)), [
        set(L("Ekspor", "Exports"), series(data.monthly.slice(-13), "exports"), "teal"),
        set(L("Impor", "Imports"), series(data.monthly.slice(-13), "imports"), "navy")], { max: 32, unit: U }),
      items: [call("US$" + B(M.balance) + L(" miliar", "bn"),
        L("Surplus Oktober 2026. Ekspor US$27,83 miliar dan impor US$26,18 miliar.",
          "October 2026 surplus. Exports reached US$27.83bn and imports US$26.18bn."))] }),
    group(L("Dua sektor menekan surplus 2026", "Both sectors contributed to the smaller surplus"),
      L("Perbandingan Januari–Oktober pada dua tahun, US$ miliar", "January–October comparison across both years, US$ billion"),
      ["BPS_OCT", "BI_OCT"], L("BPS, BRS Oktober 2026, Tabel 10. BI, Surplus Neraca Perdagangan Berlanjut",
        "BPS, October 2026 Release, Table 10. BI, October trade balance update"),
      L("Defisit migas melebar sekitar US$11,95 miliar. Surplus nonmigas turun sekitar US$11,71 miliar.",
        "The oil and gas deficit widened by about US$11.95bn. The non-oil and gas surplus fell by about US$11.71bn."),
      { ...table([[L("Arus atau saldo", "Flow or balance"), "2025", "2026"],
        ...[["exports", L("Ekspor", "Exports")], ["imports", L("Impor", "Imports")],
          ["balance_non_oil", L("Saldo nonmigas", "Non-oil and gas balance")],
          ["balance_oil", L("Saldo migas", "Oil and gas balance")],
          ["balance", L("Saldo total", "Total balance")]].map(([key, label]) => [label, B(Y[0][key]), B(Y[1][key])])],
      [427, 151, 151], 16), items: [call("−US$" + B(Y[0].balance - Y[1].balance) + L(" miliar", "bn"),
        L("Penurunan surplus barang. Impor naik 19,71%, ekspor naik 6,56%.",
          "Decline in the merchandise surplus. Imports rose 19.71% and exports rose 6.56%."), true)] }),
    group(L("Tiga bab HS menyumbang 38% ekspor", "Three HS chapters supplied 38% of exports"),
      L("Sepuluh bab terbesar pada 2025, nilai FOB dalam US$ miliar", "Ten largest chapters in 2025, FOB values in US$ billion"),
      ["BPS_X35", "BPS_M6", "CT_HS"], L("BPS, Statistik Ekspor 2025, Tabel 3.5. Uji silang UN Comtrade, HS 2022",
        "BPS, 2025 Export Statistics, Table 3.5. UN Comtrade HS 2022 cross-check"),
      L("HS 27 mencakup batu bara. Urutan sepuluh besar 2025 cocok dengan UN Comtrade. Sebagai contoh selisih nilai, ekspor HS 71 mencapai US$11,70 miliar di BPS dan US$10,48 miliar di Comtrade.",
        "HS 27 includes coal. The 2025 top-ten order matches UN Comtrade. For HS 71, BPS reports US$11.70bn and Comtrade US$10.48bn."),
      { ...ranking("hs2", "X"), items: [call(N(topThreeShare("hs2", "X"), 1) + "%",
        L("Gabungan bahan bakar mineral, lemak dan minyak, serta besi dan baja.", "Combined share of mineral fuels, fats and oils, and iron and steel."))] }),
    group(L("Impor terbesar mencakup energi dan mesin", "Energy and machinery lead the import bill"),
      L("Sepuluh bab terbesar pada 2025, nilai CIF dalam US$ miliar", "Ten largest chapters in 2025, CIF values in US$ billion"),
      ["BPS_MA3", "BPS_M6", "CT_HS"], L("BPS, Statistik Impor 2025, Lampiran 3 dan Tabel 6. UN Comtrade",
        "BPS, 2025 Import Statistics, Appendix 3 and Table 6. UN Comtrade"),
      L("Dua bab teratas hampir sama besar. Urutan sepuluh besar cocok dengan UN Comtrade. Pangsa memakai total CIF nasional BPS.",
        "The two leading chapters are close in value. The top-ten order matches UN Comtrade. Shares use BPS total CIF imports."),
      { ...ranking("hs2", "M"), items: [call(N(topThreeShare("hs2", "M"), 1) + "%",
        L("Pangsa gabungan bahan bakar mineral, mesin mekanik, dan perlengkapan listrik.",
          "Combined share of mineral fuels, mechanical machinery, and electrical equipment."))] }),
    group(L("Tiongkok menjadi tujuan ekspor terbesar", "China was the largest export destination"),
      L("Sepuluh tujuan terbesar pada 2025, nilai FOB dalam US$ miliar", "Ten largest destinations in 2025, FOB values in US$ billion"),
      ["BPS_X31", "CT_PARTNER"], L("BPS, Statistik Ekspor 2025, Tabel 3.1. UN Comtrade",
        "BPS, 2025 Export Statistics, Table 3.1. UN Comtrade"),
      L("India naik dari peringkat empat ke tiga. Urutan sepuluh besar 2025 cocok dengan UN Comtrade. Ekspor ke Thailand US$8,76 miliar di BPS dan US$7,72 miliar di Comtrade.",
        "India moved from fourth to third. The 2025 top-ten order matches UN Comtrade. Exports to Thailand were US$8.76bn in BPS and US$7.72bn in Comtrade."),
      { ...ranking("partner", "X"), items: [call(N(R("partner", "X")[0].share_of_flow_pct, 1) + "%",
        L("Pangsa ekspor barang ke Tiongkok pada 2025.", "Share of 2025 merchandise exports that went to China."))] }),
    group(L("Tiongkok memasok 36% impor barang", "China supplied 36% of merchandise imports"),
      L("Sepuluh asal impor terbesar pada 2025, nilai CIF dalam US$ miliar", "Ten largest origins in 2025, CIF values in US$ billion"),
      ["BPS_MA2", "CT_PARTNER"], L("BPS, Statistik Impor 2025, Lampiran 2. UN Comtrade",
        "BPS, 2025 Import Statistics, Appendix 2. UN Comtrade"),
      L("Urutan sepuluh besar 2025 cocok dengan UN Comtrade. Keduanya memakai pelaporan Indonesia. Akses pemasok alternatif bergantung pada produk, standar, dan kontrak.",
        "The 2025 top-ten order matches UN Comtrade. Both draw on Indonesian reporting. Supply alternatives depend on the product, standards, and contracts."),
      { ...ranking("partner", "M"), items: [call("US$" + N(R("partner", "M")[0].value_usd / 1e9) + L(" miliar", "bn"),
        L("Impor asal Tiongkok. Singapura dan Jepang berada di peringkat berikutnya.",
          "Imports originating in China. Singapore and Japan were next in the ranking."))] }),
    group(L("Bahan baku mendominasi penggunaan impor", "Materials dominate Indonesia’s import bill"),
      L("Komposisi nilai CIF menurut penggunaan, %", "CIF import composition by end-use category, %"),
      ["BPS_M3", "BPS_OCT"], L("BPS, Statistik Impor 2025, Tabel 3. BRS Oktober 2026, Tabel 9",
        "BPS, 2025 Import Statistics, Table 3. October 2026 Release, Table 9"),
      L("Pada 2025, porsi barang modal naik sementara nilai bahan baku turun. Pada Januari–Oktober 2026 bahan baku bertambah US$30,33 miliar.",
        "In 2025, the capital share grew while spending on materials fell. In the first ten months of 2026, material imports rose US$30.33bn."),
      { ...chart("bar", ["2024", "2025", L("Jan–Okt 25", "Jan–Oct 25"), L("Jan–Okt 26", "Jan–Oct 26")], [
        set(L("Bahan baku", "Materials"), material.map(r => r.intermediate_share_pct), "teal"),
        set(L("Barang modal", "Capital"), material.map(r => r.capital_share_pct), "navy"),
        set(L("Konsumsi", "Consumption"), material.map(r => r.consumption_share_pct), "gold")],
      { grouping: "stacked", max: 100, unit: "%" }), items: [call("90" + L(",71", ".71") + "%",
        L("Porsi bahan baku/penolong dan barang modal dalam impor 2025.",
          "Share of raw and supporting materials and capital goods in 2025 imports."))] }),
    group(L("Perdagangan setara 43,39% PDB pada 2025", "Trade was equivalent to 43.39% of GDP in 2025"),
      L("Ekspor dan impor barang serta jasa atas dasar harga berlaku", "Current-price trade in goods and services"),
      ["GDP_HIST", "GDP", "TIVA"], L("BPS, PDB Menurut Pengeluaran, edisi 2020–2024 dan 2021–2025. OECD, TiVA",
        "BPS, GDP by Expenditure, 2020–2024 and 2021–2025 editions. OECD TiVA"),
      L("Jelaskan pembilang dan penyebut. Keterbukaan dapat berubah bersama harga barang dan struktur input.",
        "Name the numerator and denominator. The ratio can change with commodity prices and the mix of inputs."),
      { ...chart("line", data.gdp.map(r => String(r.year)), [
        set(L("Ekspor + impor", "Exports + imports"), data.gdp.map(r => r.openness_pct), "teal"),
        set(L("Ekspor", "Exports"), data.gdp.map(r => r.exports_gdp_pct), "navy"),
        set(L("Impor", "Imports"), data.gdp.map(r => r.imports_gdp_pct), "rust")], { max: 54, unit: "%" }),
      items: [call(N(GDP.exports_gdp_pct) + "%",
        L("Ekspor terhadap PDB pada 2025. Impor setara 20,54% PDB.", "Exports relative to GDP in 2025. Imports were 20.54% of GDP.")),
        call("≈88%", L("Pangsa nilai tambah domestik dalam ekspor bruto pada 2022, menurut OECD.",
          "Domestic value-added share in gross exports in 2022, based on OECD estimates."))] }),
    group(L("Ekspor neto menahan pertumbuhan PDB", "Net exports weighed on GDP growth"),
      L("Kontribusi terhadap pertumbuhan PDB riil triwulan III secara tahunan, poin persentase",
        "Contributions to year-on-year real GDP growth in Q3, percentage points"),
      ["GDP_Q3_2025", "GDP_Q3", "GDP_BRS", "GDP_HIST", "GDP"], L("BPS, BRS PDB Triwulan III 2025 dan 2026, masing-masing Tabel 5",
        "BPS, Q3 2025 and Q3 2026 GDP releases, Table 5 in each"),
      L("Komponen impor memakai tanda pengurang. Pakai rilis triwulan masing-masing. Kontribusi tahun penuh 2025 sebesar +0,74 poin dan hasil perhitungan 2021 sebesar −0,41 poin.",
        "Imports enter with a minus sign. Each quarter uses its own release. The full-year contribution was +0.74 points in 2025 and the reconstructed 2021 figure was −0.41 points."),
      { ...chart("bar", [L("Triwulan III 2025", "Q3 2025"), L("Triwulan III 2026", "Q3 2026")], [
        set(L("Ekspor", "Exports"), q3Contributions.map(r => r.exports_pp), "teal"),
        set(L("Impor bertanda negatif", "Imports, signed"), q3Contributions.map(r => r.imports_pp_signed), "rust"),
        set(L("Ekspor neto", "Net exports"), q3Contributions.map(r => r.net_exports_pp), "navy")],
      { min: -2, max: 3, major: 1, unit: L("poin", "pp") }), items: [
        call(N(netQ3) + L(" poin", " pp"),
          L("Sumbangan ekspor neto triwulan III 2026. Pada triwulan III 2025, sumbangannya +2,15 poin.",
            "Q3 2026 net export contribution. A year earlier, it was +2.15 points."), true)] }),
    group(L("Surplus barang belum menutup arus lain", "The goods surplus fell short of other outflows"),
      L("Komponen transaksi berjalan menurut BI, US$ miliar", "Bank Indonesia current account components, US$ billion"),
      ["BI_BOP"], L("Bank Indonesia, Neraca Pembayaran Indonesia Triwulan III 2026, Lampiran Tabel 1",
        "Bank Indonesia, Q3 2026 Indonesia Balance of Payments, Appendix Table 1"),
      L("Barang BI dinilai FOB dengan penyesuaian neraca pembayaran. Arahkan perhatian ke jasa dan pembayaran pendapatan primer.",
        "BI’s goods series uses FOB valuation and balance-of-payments adjustments. Point to services and primary income payments."),
      { ...table([[L("Komponen", "Component"), "2025*", L("T II 2026*", "Q2 2026*"), L("T III 2026**", "Q3 2026**")],
        ...[["goods_balance_usd_m", L("Barang", "Goods")], ["services_balance_usd_m", L("Jasa", "Services")],
          ["primary_income_usd_m", L("Pendapatan primer", "Primary income")],
          ["secondary_income_usd_m", L("Pendapatan sekunder", "Secondary income")],
          ["current_account_usd_m", L("Transaksi berjalan", "Current account")]]
          .map(([key, label]) => [label, B(cash25[key]), B(data.bop.at(-2)[key]), B(q3[key])])],
        [325, 145, 145, 160], 15), items: [
        call("−US$" + B(-cash25.current_account_usd_m) + L(" miliar", "bn"),
          L("Saldo transaksi berjalan 2025. *Sementara. **Sangat sementara.",
            "2025 current account balance. *Provisional. **Very provisional."), true)] }),
    group(L("Surplus perjalanan pulih setelah 2021", "The travel surplus recovered after 2021"),
      L("Neraca jasa terpilih pada 2020–2025, US$ miliar", "Selected service balances in 2020–2025, US$ billion"),
      ["BI_SEKI_SERV", "BI_SERV", "BI_BOP"],
      L("Bank Indonesia, SEKI Oktober 2026, Tabel V.3. NPI Triwulan III 2026, Lampiran Tabel 3",
        "Bank Indonesia, October 2026 SEKI, Table V.3. Q3 2026 Balance of Payments, Appendix Table 3"),
      L("Perjalanan mencakup belanja pelawat. Defisit transportasi membesar dari US$4,88 miliar pada 2020 menjadi US$8,91 miliar pada 2025.",
        "Travel includes visitor spending. The transport deficit widened from US$4.88bn in 2020 to US$8.91bn in 2025."),
      { ...chart("line", annualServices.map(r => r.period), [
        set(L("Perjalanan", "Travel"), series(annualServices, "travel_balance_usd_m"), "teal"),
        set(L("Transportasi", "Transport"), series(annualServices, "transport_balance_usd_m"), "rust"),
        set(L("TIK", "ICT"), series(annualServices, "ict_balance_usd_m"), "navy"),
        set(L("Jasa bisnis lain", "Other business"), series(annualServices, "business_services_balance_usd_m"), "gold")],
      { min: -10, max: 6, major: 2, unit: U }), items: [
        call("−US$" + B(-cash25.services_balance_usd_m) + L(" miliar", "bn"),
          L("Defisit seluruh jasa pada 2025. Seri 2025 masih sementara.", "Total services deficit in 2025. The annual figures are provisional."), true)] }),
    group(L("Dampak kerja bergantung pada paparan dagang", "Labour effects vary with trade exposure"),
      L("Pasar kerja Agustus 2026 dan hasil penelitian historis",
        "The August 2026 labour market and evidence from earlier studies"),
      ["LABOR", "AMITI", "DAVIS", "KIS", "AGUSTINA", "CAMERON"],
      L("BPS, Sakernas Agustus 2026. Amiti dan Konings (2007). Agustina (2018)",
        "BPS, August 2026 labour survey. Amiti and Konings (2007). Agustina (2018)"),
      L("Amiti dan Cameron menggunakan sensus manufaktur 1991–2000. Agustina mengestimasi dampak paparan impor dengan variabel instrumental dan efek tetap di 430 kabupaten dan kota selama 2007–2013.",
        "Amiti and Cameron use the 1991–2000 manufacturing census. Agustina estimates import exposure effects with instrumental variables and fixed effects across 430 districts in 2007–2013."),
      paragraphs([
        { title: L("Pasar kerja Agustus 2026", "August 2026 labour market"), text: [
          L("147,99 juta orang bekerja. Sekitar 13,75% berada di industri pengolahan.", "147.99 million people were employed. About 13.75% worked in manufacturing."),
          L("Upah rata-rata buruh Rp3,42 juta per bulan.", "Employees averaged Rp3.42 million in monthly pay.") ] },
        { title: L("Studi pabrik dan wilayah", "Studies of firms and districts"), text: [
          L("Amiti dan Konings memperkirakan kenaikan produktivitas 12% bagi pengguna input impor ketika tarif input turun 10 poin.",
            "Amiti and Konings estimated a 12% productivity gain for importing plants after a ten-point input tariff cut."),
          L("Agustina menemukan pangsa pekerjaan manufaktur yang lebih rendah di wilayah dengan paparan impor yang meningkat.",
            "Agustina found lower manufacturing employment shares in districts facing greater import exposure.") ] },
      ])),
    group(L("Sentra ekspor tersebar di Jawa dan luar Jawa", "Major exporters span Java and other islands"),
      L("Lima provinsi asal barang terbesar pada 2025. FOB, US$ miliar", "Five leading provinces of origin in 2025. FOB, US$ billion"),
      ["BPS_X33", "BPS_OCT", "BKPM"], L("BPS, Statistik Ekspor 2025, Tabel 3.3 dan BRS Oktober 2026, Tabel 5. BKPM, Realisasi Investasi 2025",
        "BPS, 2025 Export Statistics, Table 3.3 and October 2026 Release, Table 5. BKPM, 2025 Investment Realization"),
      L("Kepulauan Riau berada pada posisi ketiga tahun penuh 2025, sedangkan Sulawesi Tengah ketiga pada Januari–Oktober 2026. Dasarnya provinsi asal barang.",
        "The Riau Islands ranked third in full-year 2025. Central Sulawesi ranked third in January–October 2026. These are provinces of origin."),
      { ...table([[L("Provinsi asal", "Province of origin"), "2025", L("Pangsa", "Share")],
        ...R("province", "X").slice(0, 5).map(r => [L(r.label, provinces[r.label] ?? r.label),
          N(r.value_usd / 1e9), N(r.share_of_flow_pct, 1) + "%"])], [390, 155, 155], 16),
      items: [call("31" + L(",72", ".72") + "%", L("Pangsa Jawa Barat, Jawa Timur, dan Sulawesi Tengah pada Januari–Oktober 2026.",
        "Share of West Java, East Java, and Central Sulawesi in January–October 2026.")),
        call("Rp" + N(obs("downstream_investment_realization", "2025"), 1) + L(" triliun", "tn"),
          L("Realisasi hilirisasi 2025 dalam cakupan BKPM, seluruh sektor yang tercakup.",
            "2025 downstream investment across the sectors covered by BKPM."))] }),
    group(L("Indonesia menghasilkan dua pertiga nikel dunia", "Indonesia produced about two-thirds of mined nickel"),
      L("Produksi tambang menurut kandungan nikel dan ekspor menurut klasifikasi HS",
        "Mine output measured in nickel content and exports by HS classification"),
      ["USGS", "BPS_X35", "WTO", "KEE_XIE"],
      L("USGS, Mineral Commodity Summaries 2026. BPS, Statistik Ekspor 2025. Kee dan Xie (2025)",
        "USGS, Mineral Commodity Summaries 2026. BPS, 2025 Export Statistics. Kee and Xie (2025)"),
      L("Kee dan Xie meneliti kebijakan 2014 memakai data pabean perusahaan 2015–2022 dan survei manufaktur. Studi menemukan kenaikan rasio nilai tambah domestik pada pengguna baja dan menguji biaya efisiensi dalam model.",
        "Kee and Xie examine the 2014 policy using 2015–2022 firm customs records and manufacturing surveys. They find higher domestic value-added ratios among steel users and model efficiency costs."),
      { ...comp(L("Ukuran", "Measure"), [
        [L("Tambang Indonesia (juta ton nikel)", "Indonesian mines (million tonnes of nickel)"), "2" + L(",31", ".31"), "2" + L(",60", ".60")],
        [L("Tambang dunia (juta ton nikel)", "World mines (million tonnes of nickel)"), "3" + L(",71", ".71"), "3" + L(",90", ".90")],
        [L("Ekspor HS 75 (" + U + ")", "HS 75 exports (" + U + ")"), ...["2024", "2025"].map(y =>
          N(data.ranks.find(r => r.scope === "hs2" && r.flow === "X" && r.code === "75" && r.year === y).value_usd / 1e9))],
      ]), items: [call(L("≈67%", "≈67%"), L("Perkiraan pangsa Indonesia pada 2025. Angka produksi dunia dibulatkan.",
        "Estimated Indonesian share in 2025. The global total is rounded."))] }),
    group(L("Sawit naik dari sisi volume dan nilai unit", "Palm oil gained in volume and unit value"),
      L("Ekspor minyak sawit dan fraksinya, HS 151110 dan 151190", "Palm oil and fractions, HS 151110 and 151190"),
      ["BPS_X36", "CT_PALM", "BPS_ESTATE", "ESDM_REPORT"],
      L("BPS, Statistik Ekspor dan Statistik Perkebunan 2025. Ditjen EBTKE, Laporan Kinerja 2025",
        "BPS, 2025 Export and Estate Crop Statistics. EBTKE, 2025 Performance Report"),
      L("UN Comtrade menempatkan ekspor HS 1511 pada US$24,42 miliar tanpa angka berat. Perkebunan rakyat mencakup 43,86% areal sawit pada 2025.",
        "UN Comtrade reports US$24.42bn in HS 1511 exports and supplies no weight for the row. Smallholders accounted for 43.86% of planted area in 2025."),
      { ...comp(L("Ukuran ekspor", "Export measure"), [
        [L("Nilai FOB", "FOB value") + " (" + U + ")", part(palm24, "value"), part(palm25, "value")],
        [L("Berat bersih (juta ton)", "Net weight (million tonnes)"), part(palm24, "weight"), part(palm25, "weight")],
        [L("Nilai unit (US$/ton)", "Unit value (US$/tonne)"), part(palm24, "unit"), part(palm25, "unit")],
      ]), items: [call("+" + N((palm25[0] / palm24[0] - 1) * 100, 1) + "%",
        L("Pertumbuhan nilai dua kode sawit pada 2025.", "2025 export value growth across the two palm oil codes.")),
        call(N(obs("biodiesel_domestic_use_report", "2025")) + L(" juta kL", "m kL"),
          L("Pemanfaatan biodiesel domestik 2025, angka belum diaudit.",
            "Domestic biodiesel use in 2025, unaudited figure."))] }),
    group(L("Ekspor alas kaki tumbuh 9,5% pada 2025", "Footwear export receipts rose 9.5% in 2025"),
      L("Rantai pasok alas kaki menghubungkan input, pabrik, dan pembeli luar negeri",
        "Footwear links imported and local materials with factories and foreign buyers"),
      ["BPS_X35", "CT_HS", "BPS_MANUF", "AMITI"],
      L("BPS, Statistik Ekspor 2025, Tabel 3.5 dan Statistik Industri Manufaktur 2024, Tabel 4.1.1",
        "BPS, 2025 Export Statistics, Table 3.5 and 2024 Manufacturing Statistics, Table 4.1.1"),
      L("Data tenaga kerja KBLI 15 mencakup perusahaan menengah dan besar di industri kulit, barang dari kulit, dan alas kaki. UN Comtrade mencatat US$7,98 miliar ekspor HS 64.",
        "KBLI 15 counts workers in medium and large firms producing leather, leather goods, and footwear. UN Comtrade records US$7.98bn in HS 64 exports."),
      { ...comp("HS 64", [
        [L("Nilai FOB", "FOB value") + " (" + U + ")", ...shoe.map(r => N(r.value_usd / 1e9))],
        [L("Berat bersih (juta ton)", "Net weight (million tonnes)"), ...shoe.map(r => N(r.weight_kg / 1e9, 3))],
        [L("Nilai unit (US$/kg)", "Unit value (US$/kg)"), ...shoe.map(r => N(r.value_usd / r.weight_kg))],
      ]), items: [call("US$" + N(shoe.at(-1).value_usd / 1e9) + L(" miliar", "bn"),
        L("Nilai ekspor alas kaki 2025.", "2025 footwear exports.")),
        call(N(obs("leather_footwear_workers_medium_large", "2024"), 0),
          L("Pekerja di industri kulit dan alas kaki skala menengah dan besar pada 2024.",
            "Workers in medium and large leather and footwear establishments in 2024."))] }),
    group(L("Berat impor minyak mentah naik, nilai per ton turun", "Crude oil imports rose in weight as unit values fell"),
      L("Nilai CIF migas dan berat bersih minyak mentah, 2024–2025", "CIF oil and gas values and net crude oil weights, 2024–2025"),
      ["BPS_M1", "BPS_OCT", "BPS_PRICES", "BI_TKM"],
      L("BPS, Statistik Impor 2025, BRS Perdagangan Oktober 2026, dan Indeks Harga Triwulan III 2026",
        "BPS, 2025 Import Statistics, October 2026 Trade Release, and Q3 2026 Trade Price Indices"),
      L("Nilai per ton mencerminkan mutu, angkutan, dan waktu pembelian. Indeks harga impor mencakup barang secara umum. BI mencatat Rp18.245 per dolar AS pada 17 November 2026.",
        "The value per tonne reflects grade, freight and purchase timing. The import price index covers merchandise broadly. BI recorded Rp18,245 per US dollar on 17 November 2026."),
      { ...comp(L("Ukuran impor", "Import measure"), oils),
        items: [call("+" + N(42.56) + "%", L("Impor migas secara nilai pada Januari–Oktober 2026 dibanding periode sama 2025.",
          "Growth in the oil and gas import bill in January–October 2026 versus the same months in 2025."), true),
          call("+" + N(obs("merchandise_import_price_qoq", "2026Q3")) + "%",
            L("Kenaikan indeks harga impor barang triwulan III 2026 dibanding triwulan II.",
              "Increase in the merchandise import price index from Q2 to Q3 2026."))] }),
    group(L("RCEP berlaku dan CEPA telah ditandatangani", "RCEP is in force and the EU CEPA is signed"),
      L("Status perjanjian untuk Indonesia per 8 Desember 2026", "Agreement status for Indonesia as of 8 December 2026"),
      ["RCEP", "CEPA", "CEPA_COUNCIL"], L("Kementerian Perdagangan, Perundingan Jasa Regional. Dewan Uni Eropa, register CEPA No. 2026017",
        "Ministry of Trade, Regional Trade Negotiations. Council of the EU, CEPA treaty register No. 2026017"),
      L("Bedakan tanggal berlaku dan tanggal tanda tangan. Ukur penggunaan preferensi ketika data penggunaan tersedia.",
        "Distinguish signature from entry into force. Evaluate preference utilization when data are available."),
      paragraphs([
        { title: "RCEP", text: [L("Berlaku bagi Indonesia sejak 2 Januari 2023.", "In force for Indonesia since 2 January 2023."),
          L("Manfaat tarif bergantung pada jadwal produk dan pemenuhan aturan asal.", "Tariff benefits depend on product schedules and meeting rules of origin.")] },
        { title: L("Indonesia–Uni Eropa CEPA", "EU–Indonesia CEPA"), text: [
          L("Ditandatangani 21 November 2026 di Brussels. Register belum mencantumkan tanggal berlaku.",
            "Signed in Brussels on 21 November 2026. The register had no entry-into-force date at the cutoff."),
          L("Penerapan sementara mengikuti penyelesaian prosedur internal.",
            "Provisional application follows completion of the required internal procedures.")] },
      ])),
    group(L("Manfaat domestik perlu diukur langsung", "Measure the gains that reach the domestic economy"),
      L("Kesimpulan untuk pemantauan perdagangan dan evaluasi kebijakan",
        "Implications for trade monitoring and policy evaluation"), ["GDP", "BI_BOP", "TIVA", "AMITI", "KIS"],
      L("BPS, PDB Menurut Pengeluaran. BI, NPI. OECD, TiVA. Amiti dan Konings (2007). Kis-Katos dan Sparrow (2015)",
        "BPS, GDP by Expenditure. BI, Balance of Payments. OECD TiVA. Amiti and Konings (2007). Kis-Katos and Sparrow (2015)"),
      L("Tutup dengan membedakan besaran yang diketahui dari pertanyaan yang membutuhkan desain evaluasi dan data pekerja.",
        "Close by identifying which outcomes are observed and which require an evaluation design and worker-level data."),
      paragraphs([
        { title: L("Pantau daya tahan", "Monitor resilience"), text: [
          L("Bandingkan saldo barang, transaksi berjalan, dan ekspor neto riil pada periode yang sepadan.",
            "Compare merchandise balances, the current account, and real net exports over matching periods."),
          L("Pantau harga unit, volume energi, serta konsentrasi pembeli dan pemasok.",
            "Track unit values, energy volumes, and concentration of buyers and suppliers.")] },
        { title: L("Uji hasil kebijakan", "Evaluate policy outcomes"), text: [
          L("Ukur manfaat input pada produktivitas, dan biaya penyesuaian pada pekerjaan serta upah.",
            "Measure input access through productivity and assess adjustment costs in employment and pay."),
          L("Nilai hilirisasi dengan pembelian lokal, pendapatan domestik, dan biaya energi.",
            "Evaluate downstream processing using local procurement, domestic income, and energy costs.")] },
      ])),
    group(L("Sumber data dan penelitian", "Data sources and empirical studies"),
      L("Cakupan 2020–2026. Batas data 8 Desember 2026.",
        "Coverage 2020–2026. Data cutoff 8 December 2026."),
      ["BPS_M6", "BPS_X35", "BPS_OCT", "GDP", "GDP_HIST", "GDP_Q3", "GDP_Q3_2025", "BI_BOP",
        "BI_SEKI_SERV", "LABOR", "CT_HS", "CT_PARTNER", "BPS_PRICES", "BPS_ESTATE", "BPS_MANUF",
        "ESDM_REPORT", "TIVA", "AMITI", "DAVIS", "KIS", "CAMERON", "AGUSTINA", "KEE_XIE"],
      "", L("Daftar pustaka lengkap dan rujukan tabel juga tersedia dalam artikel Word.",
        "The accompanying Word article includes the bibliography and source table references."),
      paragraphs([
        { title: L("Statistik dan kebijakan", "Statistics and policy"), text: [
          L("BPS. Statistik Ekspor dan Impor 2025, BRS Oktober 2026, PDB, dan Sakernas.",
            "BPS. 2025 export and import statistics, October 2026 release, GDP and labour survey."),
          L("Bank Indonesia. Neraca Pembayaran Triwulan III 2026 dan statistik jasa SEKI.",
            "Bank Indonesia. Q3 2026 Balance of Payments and SEKI services tables."),
          L("UN Comtrade untuk uji silang peringkat. OECD TiVA untuk nilai tambah dalam perdagangan.",
            "UN Comtrade for ranking checks. OECD TiVA for value added in trade.")] },
        { title: L("Penelitian empiris", "Empirical research"), text: [
          L("Amiti dan Konings (2007), Amiti dan Davis (2012), serta Amiti dan Cameron (2012) meneliti produktivitas dan upah.",
            "Amiti and Konings (2007), Amiti and Davis (2012), and Amiti and Cameron (2012) study productivity and wages."),
          L("Kis-Katos dan Sparrow (2015) serta Agustina (2018) meneliti pasar kerja daerah.",
            "Kis-Katos and Sparrow (2015) and Agustina (2018) study district labour markets."),
          L("Kee dan Xie (2025) meneliti nilai tambah pada industri pengguna baja.",
            "Kee and Xie (2025) examine value added in steel-using industries.")] },
      ])),
  ];
  return slides;
}
