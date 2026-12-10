# Data V3 / V3 data

Batas informasi / Information cutoff **10 December 2026 WIB (UTC+7)**. Source titles, locators and direct URLs are in [sources.json](sources.json) and the [V2 source register](../sources.json). The retrieval manifest records the date, exact query parameters, response counts and SHA-256 of the original V3 Comtrade and OECD responses. Live endpoints may change when publishers revise records.

| File | Coverage and units |
| --- | --- |
| [comtrade_inputs.csv](comtrade_inputs.csv) | Normalized HS 2022 records for 2022 and 2025. USD and net kg, with reported, aggregate, classification conversion, weight estimate and valuation fields. World totals follow the reporting institution. Bilateral observations apply the scope of the review. |
| [tiva_inputs.csv](tiva_inputs.csv) | OECD editions 2025 and 2026, Indonesia and World. Current US$ million. EXGR, EXGR_DVA, EXGR_FVA, VALU and FFD_DVA. |
| [market_screen.csv](market_screen.csv) | 13 products across 15 markets. Importer-reported USD, CAGR in %, Indonesian supply and market/destination shares, mirror exporter FOB, and competitor origins for the detailed cases. |
| [market_decisions.csv](market_decisions.csv) | Detailed cases with access notes in both languages, verified tariff benchmarks, risk flags, actions, and scores/ranks for three scenarios. Underlying access evidence in [cases.json](cases.json). |
| [tiva.csv](tiva.csv) | Domestic and foreign content of exports and domestic value added tied to foreign final demand. Columns name their denominator and units. Published aggregates may have residuals below US$0.1m. |
| [import_concentration.csv](import_concentration.csv) | Five Indonesian import lines in 2025. World values in USD, named-origin shares in %, and HHI based on allocated origin values. |
| [audit_v2.csv](audit_v2.csv) | Key V2 metrics, independently recalculated from pinned V2 tables, with unit and source ID. Rebuild all V2 data tables before replaying the V3 audit. |
| [impact_observations.json](impact_observations.json) | The additional sector, investment and exchange-rate scenario inputs cited in V3. |

## Metode ringkas / Methods

Only identical HS 2022 codes and valuation bases enter nominal CAGR and the importer share calculation. A tonnage CAGR uses two positive observations with the same code and weights unflagged as estimated by Comtrade. Positive Indonesian FOB is evidence of reported exports. The difference between it and the destination importer value can include valuation, shipment timing, re-exports, classification, partner attribution, and revisions. Import values can use FOB as detected in the reporter record. Competitors are the two largest retrievable other origins after excluding total, Indonesia and unspecified-partner rows.

The 17 detailed cases were selected based on observable current presence, diversification potential or identifiable trade barriers. The two market reports for Viet Nam and the United Arab Emirates produced no 2025 importer values in this extraction. Remaining pairs stay at the screening stage. Scores compare complete observations within the project basket. DVA uses the ISIC sector identified by `sector_proxy`. It measures domestic export content as an industry percentage, with no product-level or project-level allocation. Documented risk flags use a uniform 15-point penalty. Tariff benchmarks use current MFN or general customs rates for the stated line where verified. India’s benchmark is its applicable basic customs duty following the September 2026 adjustment. Preferred rates are handled in the case notes, alongside trade remedies and compliance obligations. Unknown tariff benchmarks leave scores empty. Documented hold conditions remain visible.

See the two reports for the thresholds, the 30/20/20/15/15 baseline and both sensitivity scenarios. Reproduce with `python scripts/prepare_data.py` then `python scripts/v3/analyze.py`. The default calculation uses the pinned inputs. To create new raw snapshots for comparison, run `python scripts/v3/fetch_public.py screen`, then `detail` and `oecd` with the same script. It stores responses under `.research/v3/raw` and reuses local copies by name. Run `python scripts/v3/analyze.py --pin` when intentionally replacing the V3 pinned inputs from those prepared snapshots.
