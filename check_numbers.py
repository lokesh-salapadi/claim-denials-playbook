"""Recheck the headline numbers a second way, with pandas instead of SQL.   Run: python3 check_numbers.py"""
from pathlib import Path

import pandas as pd

D = Path(__file__).parent / "data"
i = pd.read_csv(D / "insurers_2021_2025.csv", dtype={"issuer_id": str})
r = pd.read_csv(D / "denial_reasons_2025.csv", dtype={"issuer_id": str})
i = i[(i.received > 1000) & i.denied.notna()]
y = i.groupby("claim_year")[["received", "denied"]].sum()
print("Denial rate by year:", (100 * y.denied / y.received).round(1).to_dict())
a, b = (i[i.claim_year == n].set_index(["state", "issuer_id"]) for n in (2024, 2025))
both = a.index.intersection(b.index)
print(f"Same {len(both)} insurers: {100 * a.loc[both].denied.sum() / a.loc[both].received.sum():.1f}% then {100 * b.loc[both].denied.sum() / b.loc[both].received.sum():.1f}%")
check = ["No prior authorization or referral", "Patient not covered on that date", "Administrative error"]
print(f"Checkable reasons: {r[r.reason.isin(check)].denials.sum() / r.denials.sum():.1%}")
print(f"Denied claims appealed: {1000 * b.claim_appeals.sum() / b.denied.sum():.1f} in 1,000")
for name, n, won in (("Claim", "claim_appeals", "claim_appeals_won"), ("Prior authorization", "pa_appeals", "pa_appeals_won")):
    k = b[b[won].notna() & b[n].notna()]
    print(f"{name} appeals won: {k[won].sum() / k[n].sum():.1%}")
print(f"Prior authorization requests denied: {b.pa_denied.sum() / b.pa_requests.sum():.1%}")
print("KFF check, 2024:", len(a), "insurers,", f"{a.received.sum() / 1e6:.0f} million claims,", f"{a.denied.sum() / a.received.sum():.0%} denied")
