# US Hospital Capacity Analysis (HHS data, Jan 2022 to Apr 2024)

**How full were US hospitals, how hard did COVID hit ICU and bed capacity, and can the staffing data be trusted?**

A healthcare capacity study on real public data from the US Department of Health and Human Services (HHS): 54 jurisdictions, 121 weekly Sunday snapshots, 6,534 rows. The numbers are calculated only on rows where the numerator and the denominator come from the same set of reporting hospitals.

> **How this was built:** with AI assistance. AI tools (such as Claude, ChatGPT or Gemini) helped with the code, charts and documentation. Author: Salil Gokhale.
>
> **Practice project.** The dataset was provided by Skill Course as a practice workbook (real HHS public data, no simulated records). It is not a self-initiated project.

## Project status

| Part | Status |
|---|---|
| Data check and valid-row filters | Done |
| Python analysis and 6 charts (`scripts/analysis.py`) | Done |
| Tableau Public dashboard | In progress (link will be added here) |

![National inpatient bed occupancy](images/01_national_occupancy.png)

## Key findings (all observed in the data)

| # | Finding | Numbers |
|---|---|---|
| 1 | **Beds stayed about 68-77% full the whole time.** National occupancy was 74.4% in the first week, peaked at 77.2% on 8 Jan 2023 and was 72.9% on 21 Apr 2024. | min 68.5% (25 Dec 2022) |
| 2 | **COVID patients in beds fell about 96% from the peak, but total occupancy barely moved.** COVID beds went from 157,779 (16 Jan 2022) to 6,155 (21 Apr 2024). | occupancy 74.4% to 72.9% |
| 3 | **Adult ICU pressure peaked in January 2022.** ICU occupancy was 80.9% on 16 Jan 2022 and 69.3% on 21 Apr 2024. | first week 77.5% |
| 4 | **Rhode Island and Massachusetts were the fullest on the last date.** On 21 Apr 2024: RI 85.7%, MA 84.5%, WA 82.7%, MO 81.6%, MD 79.9%. | all 54 rows valid |
| 5 | **Staffing-shortage data is not reliable over time.** The share of hospitals that did not answer rose from 19% to 80%, so the shortage share (21.2% at the start, 10.1% at the end) cannot be compared across years. | jump in Jan 2023 |

**Not proven (hypothesis only):** total occupancy stayed flat while COVID beds fell, so other patients may have filled the beds. This dataset has no patient-level records, so it cannot show that. The dip to 68.5% on 25 Dec 2022 falls on a Christmas Sunday and may be a reporting gap, but the data cannot confirm it.

![COVID beds](images/04_covid_beds.png)
![Adult ICU occupancy](images/03_icu_occupancy.png)
![Top states on the last date](images/02_top_states_latest.png)

## Data quality (what I checked before trusting a ratio)

| Check | Result |
|---|---|
| Rows | 6,534 (54 jurisdictions x 121 Sundays), no duplicate date + state |
| Coverage mismatch | **179 rows (2.74%)** where `inpatient_beds_coverage` differs from `inpatient_beds_used_coverage` (WA 64, FL 39, TN 36, PR 34) |
| Effect on the national result | Small: on 8 Jan 2023 occupancy is 77.25% with all rows and 77.15% with valid rows only |
| Missing COVID bed values | 106, kept blank (no imputation) |
| Staffing question | Share of non-answers rose from 19% to 80%, so shortage share uses answered rows only |

![Coverage mismatch by jurisdiction](images/06_coverage_mismatch.png)
![Staffing reporting](images/05_staffing_reporting.png)

## Method

- **Inpatient occupancy** = beds used / beds, only where both coverage counts are equal and above zero. National values add beds and beds used first, then divide (not an average of state percentages).
- **Adult ICU occupancy** = occupied adult ICU beds / staffed adult ICU beds, same coverage rule.
- **COVID beds** = sum of `inpatient_beds_used_covid` where COVID coverage is above zero.
- **Staffing shortage share** = hospitals reporting a critical shortage / (yes + no). "Did not report" is shown separately.
- Each Sunday is a snapshot, so values are compared, never added across weeks.

## How to run

```bash
pip install -r requirements.txt
python scripts/analysis.py      # prints every number above and redraws images/
```

## Files

| Path | What it is |
|---|---|
| `data/Hospital_Capacity_Clean.xlsx` | The `Data` sheet of the practice workbook, header in row 1 |
| `scripts/analysis.py` | Valid-row filters, all numbers and the 6 charts |
| `images/` | Charts used in this README |

## Limits

- Historical, COVID-era US data. Not patient-level, and not Indian hospital data.
- Weekly snapshots, not weekly totals. The extract ends on 21 Apr 2024, so it does not show full-year 2024.
- State totals can use each hospital's latest report from the previous four days, and the source can revise old values later.

## Source and credit

HHS hospital capacity data, https://datahub.hhs.gov/d/g62h-syeh (extracted 21 Oct 2026 in the Skill Course practice workbook). Source credit and scope are kept as the workbook asks.

## Next

Publish the Tableau Public dashboard (bed and ICU occupancy, COVID beds, top states, staffing reporting, data-quality card) and add the link and a screenshot here.
