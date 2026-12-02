# IRVE-3 Genuine Flight Reference Data — Provenance Record

Acquired 2026-12-02 in response to the audit finding that the pipeline's
validation references are self-referential (q_target taken from StellarOrion's
own DSMC load; tau derived from a mis-filed flight key). This file records
**which IRVE-3 numbers are genuinely flight-derived** and which are
model/reconstruction-derived, with source citations. No thesis or code default
is changed by this file — it is a reference artifact only.

## Downloaded primary sources (NASA NTRS, public domain)

All four PDFs were downloaded from `https://ntrs.nasa.gov/api/citations/<id>/downloads/<id>.pdf`
into this directory; text extracted with `pdftotext` to `.txt` alongside each PDF.

| File | NTRS ID | Title |
|------|---------|-------|
| `NTRS_20130013398.pdf` | 20130013398 | IRVE-3 Post-Flight Reconstruction (A.D. Olds, 2013) |
| `NTRS_20140000147.pdf` | 20140000147 | Flight Performance of IRVE-3 |
| `NTRS_20130013167.pdf` | 20130013167 | IRVE-3 mission overview (launched Wallops 2012-07-23) |
| `NTRS_20140005464.pdf` | 20140005464 | ACS AAS-13-077 IRVE-3 flight performance |

Additional sources identified by web search (not downloaded in this batch):
- NTRS 20170002210 (slide): "Peak Heating 14.4 W/cm2, 678 s, 50 km, Mach 7 (peak Mach 9.8)".
- NASA HIAD results page: "peak loads of about 20 g and 15 W/cm2".
- AIAA SciTech 2025 (NTRS 20240015418): IRVE-3 peak heat flux 15 W/cm2.

## Flight-derived / flight-gauge-confirmed quantities (with direct quotes)

| Quantity | Value | Source | Provenance |
|----------|-------|--------|------------|
| Entry Mach | ~10 | 20130013398, 20140005464 | flight reconstruction |
| Peak deceleration | 20 – 20.2 g | 20130013398 ("peak deceleration of 20 g's"), 20140000147 ("20.2G's") | flight-accelerometer / reconstruction |
| Apogee | 469 km | NTRS 20170002210 | mission |
| Peak stagnation heat flux | ~14 W/cm2 (one source 14.4 W/cm2) | 20130013398 ("peak heat rate of 14 W/cm2"), 20140000147 ("peak of 14.4 W/cm2") | **CFD/trajectory reconstruction, co-plotted against & confirmed by on-board heat-flux gauges**; cold-wall 300 K TPS requirement context |
| Heat-flux gauge agreement | gauges "closely matched the heat flux calculations from the trajectory reconstruction effort" | 20140000147 | five nose heat-flux gauges flew; high-quality data |

### Critical caveat on the 14 / 14.4 W/cm2 number

From 20130013398 (lines ~542-552 of extracted text): the TPS design objective was
a **cold-wall (300 K) heat flux above 12 W/cm2**; "CFD was designated pre-flight as
the method used for confirmation that re-entry heating met the 12 W/cm2
requirement... CFD runs are performed along the BET using the design OML geometry
to determine the peak heat flux on the vehicle nose at each selected time point."
Figure 13 co-plots CFD heat-flux solutions against the reconstruction using the
pre-flight aeroheating indicator, with ~10% error bars. Therefore the widely
quoted "14.4 W/cm2 peak" is a **reconstruction/CFD value confirmed by gauges**,
not a raw gauge-only measurement, and it is a **cold-wall** figure.

## NOT flight-measured — model-derived (do not mislabel)

| Quantity | Value in pipeline | Actual provenance |
|----------|-------------------|-------------------|
| Integrated total heat load Q | 195.0577 J/cm2 | Rapisarda (2023) Table 4.10 / NASA TP-2013-4012 trajectory integration (MCD v6.1 atmosphere). **No flight-measured integrated Q was found in the downloaded PDFs.** |
| Peak flux 14.361 W/cm2 | 14.361 | Same Rapisarda Table 4.10 / trajectory-integrated model column, not a distinct gauge value. |
| Dwell time tau | 13.5825 s | Derived as `flight_q / flux_ref = 195.0577 / 14.361`. Because both inputs are model-derived (and flight_q is filed under a mis-filed `irve3_flight` key), this tau is **not a flight-measured heating duration**. A genuine flight pair would be ~188.00 / 13.80 ≈ 13.62 s, but that pair itself needs a citable source. |

## Bottom line for the validation-ref discrepancy

The audit's "genuine flight pair ≈ 188.00 / 13.80 = 13.62 s" is **not confirmed**
by these NASA documents: they support peak flux (~14–14.4 W/cm2, cold-wall,
reconstruction+gauges), peak decel (~20 g), Mach ~10, but give **no integrated
heat load Q or heating duration**. The pipeline's Q=195.0577 and flux=14.361
remain model-derived Rapisarda Table 4.10 values. Any correction of the
self-referential references must therefore state clearly whether it anchors to
(a) flight-derived peak flux/decel, or (b) model-derived integrated load — and
must not present a model value as a flight measurement.
