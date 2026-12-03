# 🛡️ CyberShield – Scam & Phishing Detector (Mini Project)

CyberShield checks a **message** (SMS / WhatsApp / email text) or a **URL** and tells you:

1. a **risk score** (0–100),
2. a **risk category** – `Low`, `Medium`, `High` or `Critical`,
3. a **simple explanation** of why, and what to do next.

**SDG link:** SDG 16 (Peace, Justice & Strong Institutions – reducing fraud) and SDG 12 (Responsible Consumption – protecting buyers from fake offers/products).

---

## How it works

```
 Message ─► TF-IDF (word 1-2 grams) ─► Logistic Regression ─┐
        └─► extracts links ─► URL model                     ├─► Risk engine ─► score + category + explanation
 URL ─────► TF-IDF (char 3-5 grams) + 17 hand-made features ┘     (ML probability + rule checks)
            (length, IP address, '@', HTTPS, risky TLD, shortener, fake-brand check, ...)
```

| Score | Category |
|-------|----------|
| 0 – 24 | 🟢 Low |
| 25 – 49 | 🟡 Medium |
| 50 – 74 | 🟠 High |
| 75 – 100 | 🔴 Critical |

The **ML part** gives a scam probability. The **rule part** adds points for clear red flags (OTP requests, urgency, IP-address links, fake brand names…) and produces the plain-English reasons.

## Folder structure

```
cyberShield/
├── app.py                    # Streamlit web app  (streamlit run app.py)
├── cli.py                    # command-line version + batch report
├── requirements.txt
├── README.md
├── data/
│   ├── generate_datasets.py  # builds the CSV datasets (synthetic)
│   ├── messages.csv          # text,label   (900 rows, 1 = scam, 0 = safe)
│   ├── urls.csv              # url,label    (900 rows, 1 = malicious, 0 = safe)
│   └── sample_inputs.csv     # demo inputs for `cli.py batch`
├── src/
│   ├── features.py           # URL features + rule checks
│   ├── train.py              # trains both TF-IDF models
│   └── predict.py            # risk engine (score, category, explanation)
├── models/                   # saved models (created by training)
├── outputs/                  # metrics.txt, report.csv
└── tests/
    └── test_cybershield.py   # unit tests
```

## Setup & run

```bash
pip install -r requirements.txt
python data/generate_datasets.py     # optional: regenerate datasets
python -m src.train                  # train models (also happens automatically on first run)
streamlit run app.py                 # open the web app
```

Without Streamlit:

```bash
python cli.py message "URGENT: Your SBI account is suspended. Verify KYC at http://sbi-secure-login.xyz"
python cli.py url http://192.168.4.5/paytm/login.php
python cli.py batch                  # writes outputs/report.csv
python -m unittest discover -s tests -v
```

## Example output

```
Message: URGENT: Your SBI account has been suspended. Verify your KYC immediately at http://sbi-secure-login.xyz/verify

Risk category : Critical  (score 94/100)
Explanation   : This is almost certainly a scam or phishing attempt. Main reasons: it uses words common in
                scam messages ('http', 'verify', 'immediately', 'login'); it creates fear or urgency; it
                contains a risky link (http://sbi-secure-login.xyz/verify...).
What to do    : Do NOT click, reply or pay. Delete it, block the sender and report it (cybercrime.gov.in / 1930).
```

```
Message: Your OTP for HDFC login is 482913. Do not share it with anyone.
Risk category : Low (score 2/100)  ->  This looks safe.
```

## About the datasets (important)

The included CSVs are **synthetic** – generated from templates in `data/generate_datasets.py` (Indian-style bank/KYC/UPI/courier scams, plus safe messages and real-looking safe URLs). The model scores ~100% on its own test split because test and training rows come from the same templates, so **do not quote that number as real-world accuracy**.

For a stronger project, replace the CSVs with real data (same column names) and retrain:
- Messages: UCI *SMS Spam Collection*
- URLs: Kaggle *Malicious URLs dataset*, PhishTank / OpenPhish feeds

Then report the accuracy / precision / recall from `outputs/metrics.txt`.

## Limitations

- It gives a risk *estimate*, not a guarantee; new scam styles can be missed.
- Does not visit links or check domain age / blacklists (possible future work: VirusTotal / Google Safe Browsing API).
- English (and Indian-English) text only.

## Future work

Fake product-review detection, Hindi/Kannada/Marathi messages, browser extension, Safe Browsing API, user feedback loop to retrain.
