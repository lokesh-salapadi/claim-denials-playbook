"""Load the two CSV files into SQLite, run the SQL and save each answer in output/.

Run:  python3 run_analysis.py      (Python 3 only, nothing to install)
"""
import csv
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent


def load(con, table, path):
    with open(path, newline="", encoding="utf-8") as f:
        head, *rows = csv.reader(f)
    con.execute(f"CREATE TABLE {table} ({', '.join(c + ' TEXT' for c in head)})")
    con.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(head))})", rows)


def main():
    db = HERE / "denials.db"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    load(con, "insurers_raw", HERE / "data" / "insurers_2021_2025.csv")
    load(con, "reasons_raw", HERE / "data" / "denial_reasons_2025.csv")
    con.executescript((HERE / "sql" / "01_clean.sql").read_text())
    (HERE / "output").mkdir(exist_ok=True)
    for name, sql in re.findall(r"-- name: (\w+)\n(.*?;)", (HERE / "sql" / "02_analysis.sql").read_text(), re.S):
        cur = con.execute(sql)
        head, rows = [c[0] for c in cur.description], cur.fetchall()
        with open(HERE / "output" / f"{name}.csv", "w", newline="") as f:
            csv.writer(f).writerows([head, *rows])
        print(f"\n{name}  ({len(rows)} rows)\n  " + " | ".join(head))
        for r in rows[:9]:
            print("  " + " | ".join(str(x) for x in r))
    con.commit()


if __name__ == "__main__":
    main()
