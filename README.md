# Claim denials playbook

**[Open the live dashboard](https://lokesh-salapadi.github.io/claim-denials-playbook/)**

Why do health insurers deny claims, and which denials can a billing team prevent?
This project answers that with five years of federal data and turns it into a lookup tool: pick an insurer and see what to check before the claim goes out.

## The problem
Hospitals spent an estimated $43 billion in 2025 trying to collect payment from insurers, according to the American Hospital Association ([HIMSS summary](https://www.himssconference.com/blog/five-challenges-facing-healthcare-in-2027/)). Every denied claim costs staff time, and patients can be left with the bill.

## Findings
- **15.7% of in-network claims were denied in 2025**, 84 million out of 534 million.
- **37% of denial reasons can be checked first:** administrative errors (18%), missing authorization or referral (11%) and patients not covered on that date (8%).
- **About 3 in every 1,000 denied claims were appealed.** 27% of those appeals were won. For prior authorizations, 39% were won.
- **The rate fell in 2025.** Among the 119 insurers that reported in both years, it went from 18.8% to 16.5%.

## What to do with it
| Denial reason | Check before billing |
|---|---|
| Administrative error | Duplicates, missing fields, late filing, code mismatches |
| No prior authorization or referral | The authorization number is on file before the visit |
| Patient not covered on that date | Eligibility the day before and the day of service |

`output/q5_first_check.csv` lists the top checkable reason for each insurer.

## Data
[CMS Transparency in Coverage public use files](https://www.cms.gov/marketplace/resources/data/public-use-files), file years 2023 to 2027, which cover claims from 2021 to 2025. They hold insurer totals only, with no patient data.

The method was checked against [KFF's analysis of 2024 claims](https://www.kff.org/patient-consumer-protections/claims-denials-and-appeals-in-aca-marketplace-plans-in-2024/). Both give 157 insurers, 451 million claims and a 19% denial rate.

## Run it
```
python3 run_analysis.py    # CSV files into SQLite, runs the SQL, saves output/
python3 build_page.py      # builds index.html
python3 check_numbers.py   # rechecks the headline numbers with pandas
```
To download fresh data first: `pip install pandas openpyxl`, then `python3 get_data.py`.

## Limits
- It covers individual HealthCare.gov plans only. Connecticut runs its own marketplace, so it isn't included.
- Insurers report their own numbers. One insurer (Capital Health Plan, Florida) shows a 96% denial rate, which may be a reporting error. It is flagged in the tool and kept in the totals.
- More than a third of reasons are labelled only "other".
- Denial reasons cover plans still sold in 2027, about three quarters of all claims. One claim can have several reasons.
- CMS hides counts under 10, so appeal numbers are slightly low.
