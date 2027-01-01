"""Build index.html from denials.db. Every number on the page comes from a query."""
import json
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
STATES = dict(AK="Alaska", AL="Alabama", AR="Arkansas", AZ="Arizona", DE="Delaware", FL="Florida", HI="Hawaii", IA="Iowa", IN="Indiana", KS="Kansas", LA="Louisiana", MI="Michigan", MO="Missouri", MS="Mississippi", MT="Montana", NC="North Carolina", ND="North Dakota", NE="Nebraska", NH="New Hampshire", OH="Ohio", OK="Oklahoma", OR="Oregon", SC="South Carolina", SD="South Dakota", TN="Tennessee", TX="Texas", UT="Utah", WI="Wisconsin", WV="West Virginia", WY="Wyoming")


def main():
    con = sqlite3.connect(HERE / "denials.db")
    q = lambda s, *a: con.execute(s, a).fetchall()
    sql = dict(re.findall(r"-- name: (\w+)\n(.*?;)", (HERE / "sql" / "02_analysis.sql").read_text(), re.S))

    trend = [[r[0], r[4]] for r in q(sql["q1_trend"])]
    rec, den = q("SELECT SUM(received), SUM(denied) FROM insurer WHERE claim_year = 2025")[0]
    reasons = [[r[0], r[2]] for r in q(sql["q3_reasons"])]
    check = {r: [c, t] for r, c, t in q("SELECT reason, checkable, check_first FROM reason_group")}
    checkable = 100 * sum(v for k, v in reasons if check[k][0]) / sum(v for _, v in reasons)
    claim, pa = q(sql["q4_appeals"])
    pa_req, pa_den = q("SELECT SUM(pa_requests), SUM(pa_denied) FROM insurer WHERE claim_year = 2025")[0]

    by = {}
    for s, i, r, n in q("SELECT state, issuer_id, reason, CAST(denials AS INT) FROM reasons_raw"):
        by.setdefault((s, i), []).append([r, n])
    ins = [dict(s=s, n=n, r=r, k=k, pr=pr, pd=pd, af=af, aw=aw, qf=qf, qw=qw, w=by.get((s, i), []))
           for s, i, n, r, k, pr, pd, af, aw, qf, qw in q(
               "SELECT state, issuer_id, issuer, received, denied, pa_requests, pa_denied, claim_appeals, claim_appeals_won, pa_appeals, pa_appeals_won FROM insurer WHERE claim_year = 2025")]
    data = dict(
        reasons=reasons, check=check, trend=trend, us=100 * den / rec, same=q(sql["q2_same_insurers"])[0],
        names={s: STATES[s] for s in sorted({x["s"] for x in ins})}, ins=ins, sql=sql["q5_first_check"].strip(),
        nums=[[f"{100 * den / rec:.1f}%", f"of {rec / 1e6:.0f} million in-network claims were denied"],
              [f"{checkable:.0f}%", "of denial reasons are ones a billing team can check first"],
              [f"{1000 * claim[2] / claim[1]:.0f} in 1,000", "denied claims were appealed to the insurer"],
              [f"{pa[4]:.0f}%", "of prior authorization appeals were won"]],
        appeals=[["Denied claims", f"{claim[2]:,.0f} appeals, from {claim[1] / 1e6:.0f} million denied claims", claim[4]],
                 ["Denied prior authorizations", f"{pa[2]:,.0f} appeals, from {pa_den / 1e6:.2f} million denials. Insurers denied {100 * pa_den / pa_req:.0f}% of requests.", pa[4]]])
    page = (HERE / "page_template.html").read_text()
    (HERE / "index.html").write_text(page.replace("/*DATA*/", json.dumps(data, separators=(",", ":")).replace("</", "<\\/")))
    print("Built index.html:", data["nums"])


if __name__ == "__main__":
    main()
