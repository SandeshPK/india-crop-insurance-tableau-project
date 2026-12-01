# India Crop Insurance Analysis (PMFBY, 2020 to 2026)

An end-to-end data analysis of **Pradhan Mantri Fasal Bima Yojana (PMFBY)**, India's flagship crop insurance scheme. The project turns state-wise public data into interactive Tableau dashboards, a 4-slide business presentation, and a plain-language guide, and answers one question:

> **How can PMFBY stay affordable, fair, and widely adopted?**

*Data as of 1 November 2026. Coverage: Kharif and Rabi seasons, 2020 to 2026.*

---

## Table of Contents

1. [Business Problem](#1-business-problem)
2. [Objectives](#2-objectives)
3. [Dataset](#3-dataset)
4. [Approach](#4-approach)
5. [Key Metrics](#5-key-metrics)
6. [Key Findings](#6-key-findings)
7. [Dashboards](#7-dashboards)
8. [Recommendations](#8-recommendations)
9. [Deliverables and Repository Structure](#9-deliverables-and-repository-structure)
10. [Tools](#10-tools)
11. [Limitations and Notes](#11-limitations-and-notes)
12. [Author](#12-author)

---

## 1. Business Problem

PMFBY insures a farmer's crop against floods, drought, hail, and pests. Farmers pay a small share of the premium (about 2% for Kharif food crops, 1.5% for Rabi food crops, and 5% for commercial and horticulture crops). Central and state governments pay the rest to insurance companies.

Over seven years the scheme has grown large, but three issues stand out:

- **Enrolment peaked in 2024** and has since eased.
- **Cover is concentrated** in a few states.
- **Claims vary widely by state**, from 19% to 97% of premium among the largest states.

## 2. Objectives

- Build a clean, analysis-ready state-wise dataset from the public PMFBY dashboard.
- Track enrolment, area, sum insured, premium, and claims over time and by state.
- Create derived metrics (claims ratio, cover per hectare, cost per Rs 100 of cover) to compare states and years fairly.
- Present findings and recommendations to both technical and non-technical audiences.

## 3. Dataset

| Item | Detail |
|---|---|
| File | `pmfby_statewise_2020-2026.csv` |
| Source | PMFBY public dashboard (pmfby.gov.in), collected into a single CSV |
| Grain | One row per **State/UT x Year x Season** |
| Size | 273 rows, 32 columns |
| Coverage | 25 States/UTs, 2020 to 2026, Kharif (149 rows) and Rabi (124 rows) |
| Missing values | None |

**Column groups**

| Group | Columns |
|---|---|
| Identifiers | `Year`, `Season`, `Scheme`, `State_UT` |
| Scale | `Notified_Districts`, `Insurance_Units`, `Farmers`, `Application_Loanee`, `Application_Non_Loanee`, `Area_Insured_Thousand_Ha` |
| Premium and cover | `Farmers_Premium_Lac`, `State_Premium_Lac`, `GOI_Premium_Lac`, `Sum_Insured_Lac` |
| Farmer profile (%) | `Gender_*`, `Category_SC/ST/OBC/GEN`, `Farmer_Marginal/Small/Others` |
| Claims | `Claim_Prevented_Sowing`, `Claim_Localized`, `Claim_Mid_Term`, `Claim_Yield_Based`, `Claim_Post_Harvest`, `Claim_WBCIS`, `Total_Claim_Paid_Lac`, `Total_Farmer_Benefit_Actual` |

Monetary columns are in **lakh** (1 lakh = 100,000); dashboards convert to **crore** (1 crore = 100 lakh).

## 4. Approach

1. **Collect**: gathered state-wise data by year and season from the PMFBY dashboard into one combined CSV.
2. **Validate**: checked completeness (no missing values) and reconciled CSV totals against the official dashboard tiles.
3. **Derive metrics**: calculated applications, total premium, claims ratio, cover per hectare, and cost per Rs 100 of cover.
4. **Visualize**: built two Tableau dashboard pages (coverage by state, trends by year).
5. **Interpret**: separated real trends from timing effects (2026 is a partial year) by comparing Kharif with Kharif and Rabi with Rabi.
6. **Communicate**: produced a 4-slide deck and a layman guide explaining every term and chart.

## 5. Key Metrics

| Metric | Definition |
|---|---|
| **Applications** | `Application_Loanee + Application_Non_Loanee`. One farmer is counted again every season, so this is not the number of unique farmers. |
| **Total premium** | Farmer share + state share + central (GOI) share |
| **Claims ratio** | Total claims paid / total premium |
| **Cover per hectare** | Sum insured / area insured |
| **Cost per Rs 100 of cover** | Total premium / sum insured x 100 |

## 6. Key Findings

**Scale (2020 to 2026)**

| Applications | Area insured | Sum insured | Farmer share | Claims paid |
|---|---|---|---|---|
| 7,805 lakh | 2,922 lakh ha | Rs 14.8 lakh crore | Rs 21,968 crore | Rs 99,106 crore |

Farmers paid about Rs 22,000 crore and received about Rs 99,000 crore in claims, roughly **Rs 4.5 back for every Re 1 paid**, because governments fund most of the premium.

**1. Enrolment peaked in 2024.**
Applications grew **2.4x** from 614 lakh (2020) to 1,492 lakh (2024), then eased to 1,364 lakh (2025). Kharif 2025 (206 lakh) was well below Kharif 2024 (366 lakh), so the dip after 2024 is real. The low 2026 bar is mostly timing, since Rabi 2026-27 has barely opened.

**2. Cover is concentrated in three states.**
Rajasthan, Madhya Pradesh, and Maharashtra account for **53% of applications** (Rajasthan alone 28%) and about **73% of insured land**.

**3. Each hectare is insured for more, at a lower price.**
Cover per hectare rose about **25%** between 2020 and 2025 (Rs 43,900 to Rs 54,800). Premium fell from Rs 29,957 crore to Rs 17,203 crore, and the cost per Rs 100 of cover roughly halved (Rs 15.6 to Rs 7.9).

**4. Claims ratios differ sharply across states.**
Overall, **60%** of premium is returned as claims. Among states with premium above Rs 4,000 crore:

| State | Claims as % of premium |
|---|---|
| Haryana | 97% |
| Karnataka | 84% |
| Rajasthan | 71% |
| Maharashtra | 65% |
| Madhya Pradesh | 56% |
| Uttar Pradesh | 54% |
| Tamil Nadu | 54% |
| Chhattisgarh | 36% |
| Odisha | 32% |
| Andhra Pradesh | 19% |

A high ratio means farmers are being paid but strains insurers and governments. A low ratio can mean good weather or hard-to-access claims; the data alone cannot say which.

**5. Yield-based claims dominate.**
By claim type: yield-based **76%**, localized calamity **14%**, mid-season adversity **6%**, post-harvest **3%**, prevented sowing under **1%**. Accurate crop-yield measurement is therefore central to fair payouts.

**6. Recent claims are still settling.**
Claims were about 51% of premium in 2024 and 67% in 2025. The 2026 claims bar (Rs 164 crore) is only the start, as claims are paid months after harvest.

## 7. Dashboards

**Page 1 (`dashboard-page-1.png`): How the story changed year by year**
State enrolment map, and yearly trends for applications, area insured, sum insured, net gross premium, and claims paid.

![Dashboard page 1](dashboard/dashboard-page-1.png)

**Page 2 (`dashboard-page-2.png`): Who is covered and who gets paid**
Headline tiles, applications by state, area insured by state, paid claims by state, and a state-wise coverage and claims table.

![Dashboard page 2](dashboard/dashboard-page-2.png)

## 8. Recommendations

These are suggestions from this analysis, not government policy.

| Move | Rationale |
|---|---|
| **1. Widen the base** | Push Rabi and voluntary enrolment beyond Rajasthan, Madhya Pradesh, and Maharashtra to reduce concentration. |
| **2. Pay fairly, on time** | Use satellite and drone yield data to reduce disputes, since 76% of claim money is yield-based. Pay interest on late claims. |
| **3. Price for the long run** | Monitor states near 100% claims-to-premium (Haryana, Karnataka). Prices that are too low with claims still high may push insurers out. |
| **4. Cover new risks** | Add localized risks such as wild-animal damage and paddy waterlogging, with timely app-based reporting. |

## 9. Deliverables and Repository Structure

```
crop-insurance-analysis/
├── README.md
├── data/
│   └── data_get_script.py
│   └── pmfby_statewise_2020-2026.csv
├── dashboard/
│   ├── dashboard-page-1.png
│   └── dashboard-page-2.png
└── docs/
    ├── PMFBY_Crop_Insurance_ppt.pdf          (4-slide business presentation)
```

## 10. Tools

- **Tableau**: interactive dashboards
- **CSV**: analysis-ready dataset
- **Presentation and PDF guide**: stakeholder communication

## 11. Limitations and Notes

- **2026 is a partial year.** Kharif is nearly complete, but Rabi 2026-27 has barely started. Compare Kharif with Kharif and Rabi with Rabi.
- **Applications are not unique farmers.** The same farmer is counted in every season.
- **Derived metrics are my own calculations** (claims ratio, cover per hectare, cost per Rs 100 of cover, Rs 4.5 per Re 1) and are not official figures.
- **Claims lag.** Recent years can still rise as claims settle.
- **High claims ratio is not automatically bad or good.** It needs to be read alongside weather, loss events, and claim-process quality.

## 12. Author

**Sandesh Kalambe**: AI Software Developer, Pune, India

- Email: sanpkalambe@gmail.com
- LinkedIn: [linkedin.com/in/sandeshkalambe04](https://linkedin.com/in/sandeshkalambe04)
- GitHub: [github.com/SandeshPK](https://github.com/SandeshPK)