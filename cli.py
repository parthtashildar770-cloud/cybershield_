"""Command-line version (no Streamlit needed).

    python cli.py message "URGENT your account is suspended, verify at http://sbi-login.xyz"
    python cli.py url http://192.168.4.5/paytm/login.php
    python cli.py batch          # scores data/sample_inputs.csv -> outputs/report.csv
"""
import csv
import sys
from pathlib import Path

from src.predict import analyze_message, analyze_url

ROOT = Path(__file__).resolve().parent


def pretty(r):
    print(f"\nRisk category : {r['risk_category']}  (score {r['risk_score']}/100)")
    print(f"Explanation   : {r['explanation']}")
    print(f"What to do    : {r['advice']}\n")


def batch():
    out = ROOT / "outputs" / "report.csv"
    rows = []
    with open(ROOT / "data" / "sample_inputs.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fn = analyze_url if row["type"] == "url" else analyze_message
            r = fn(row["input"])
            rows.append([r["type"], row["input"], r["risk_score"], r["risk_category"], r["explanation"]])
            print(f"[{r['risk_category']:<8}] {r['risk_score']:>3}  {row['input'][:70]}")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["type", "input", "risk_score", "risk_category", "explanation"])
        w.writerows(rows)
    print(f"\nSaved {out}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] in ("message", "url"):
        pretty((analyze_message if sys.argv[1] == "message" else analyze_url)(" ".join(sys.argv[2:])))
    elif len(sys.argv) == 2 and sys.argv[1] == "batch":
        batch()
    else:
        print(__doc__)
