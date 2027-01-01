"""Download the CMS Transparency in Coverage files and save two tidy CSV files in data/.

Run:  python3 get_data.py      (needs pandas and openpyxl)
Each yearly file covers claims from two years earlier: the 2027 file covers 2025 claims.
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
URL = "https://download.cms.gov/marketplace-puf/{}/transparency-in-coverage-puf.zip"
FILE_YEARS = range(2023, 2028)

# Column name after "Plan_Number_Claims_Denied_" -> plain-language reason
REASONS = {
    "Referral_Required": "No prior authorization or referral",
    "Due_To_Member_Not_Covered": "Patient not covered on that date",
    "Due_To_Administrative_Reason": "Administrative error",
    "Services_Excluded": "Service not covered by the plan",
    "Due_To_Enrollee_Benefit_Limit_Reached": "Benefit limit reached",
    "Not_Medically_Necessary_Excluding_Behavioral_Health": "Not medically necessary",
    "Not_Medically_Necessary_Behavioral_Health_Only": "Not medically necessary",
    "Due_To_Investigational_Experimental_Cosmetic_Procedure": "Experimental or cosmetic",
    "Other": "Other, not explained",
}


def number(s):
    """Text to number. CMS marks hidden small counts with ** and missing data with *; both become empty."""
    return pd.to_numeric(s.astype(str).str.replace(",", "").str.strip(), errors="coerce")


def read_year(year):
    raw = urllib.request.urlopen(URL.format(year), timeout=120).read()
    z = zipfile.ZipFile(io.BytesIO(raw))
    book = pd.ExcelFile(io.BytesIO(z.read(z.namelist()[0])))
    sheet = next(s for s in book.sheet_names if "Ind QHP" in s)   # individual medical plans only
    d = book.parse(sheet, header=None, dtype=str)
    top = next(i for i in range(6) if "State" in d.iloc[i].tolist())
    d.columns = [str(c).strip().replace(" ", "_").replace("\n", "_").replace('"', "") for c in d.iloc[top]]
    return d.iloc[top + 1:].reset_index(drop=True)


def main():
    (HERE / "data").mkdir(exist_ok=True)
    issuers = []
    for year in FILE_YEARS:
        d = read_year(year)
        # Insurer totals repeat on every plan row, so keep one row per insurer and state.
        one = d.drop_duplicates(["State", "Issuer_ID"])
        new = "Issuer_Claims_Received_In_Network" in d.columns
        get = lambda c: number(one[c]) if c in one.columns else None
        out = pd.DataFrame({
            "claim_year": year - 2, "state": one["State"], "issuer_id": one["Issuer_ID"], "issuer": one["Issuer_Name"].str.strip(),
            "received": get("Issuer_Claims_Received_In_Network" if new else "Issuer_Claims_Received"),
            "denied": get("Issuer_Claims_Denied_In_Network" if new else "Issuer_Claims_Denials"),
            "pa_requests": get("Issuer_Pre_Service_Benefit_Requests_Received"),
            "pa_denied": get("Issuer_Pre_Service_Benefit_Requests_Denied"),
            "claim_appeals": get("Issuer_Internal_Appeals_Claims_Filed"),
            "claim_appeals_won": get("Issuer_Number_Internal_Appeals_Claims_Overturned"),
            "pa_appeals": get("Issuer_Internal_Appeals_Pre_Service_Benefit_Requests_Filed"),
            "pa_appeals_won": get("Issuer_Number_Internal_Appeals_Pre_Service_Benefit_Requests_Overturned"),
        })
        issuers.append(out)
        print(f"{year} file: {len(d):,} plans, {len(one)} insurers")
    pd.concat(issuers).to_csv(HERE / "data" / "insurers_2021_2025.csv", index=False, float_format="%.0f")

    parts = []
    for col, reason in REASONS.items():
        parts.append(pd.DataFrame({"state": d["State"], "issuer_id": d["Issuer_ID"], "plan_id": d["Plan_ID"],
                                   "reason": reason, "denials": number(d[f"Plan_Number_Claims_Denied_{col}_In_Network"])}))
    r = pd.concat(parts).dropna(subset=["denials"]).query("denials > 0")
    r = r.groupby(["state", "issuer_id", "reason"], as_index=False).denials.sum()
    r.to_csv(HERE / "data" / "denial_reasons_2025.csv", index=False, float_format="%.0f")
    print(f"Saved {len(r):,} insurer and reason totals")


if __name__ == "__main__":
    main()
