"""CyberShield risk engine: ML (TF-IDF) probability + rule checks -> score, category, explanation."""
import re
from pathlib import Path

import joblib

from src.features import is_trusted, parse, url_rule_flags

MODELS = Path(__file__).resolve().parent.parent / "models"
_cache = {}

LEADS = {
    "Low": "This looks safe.",
    "Medium": "Be careful - a few things look suspicious.",
    "High": "This is likely a scam or phishing attempt.",
    "Critical": "This is almost certainly a scam or phishing attempt.",
}
ADVICE = {
    "Low": "No major warning signs. Still, never share OTP, PIN or passwords with anyone.",
    "Medium": "Do not click or reply yet. Verify using the official app or website you type yourself.",
    "High": "Do not click links, call numbers or share any details. Block and report the sender.",
    "Critical": "Do NOT click, reply or pay. Delete it, block the sender and report it (cybercrime.gov.in / 1930).",
}

URL_RE = re.compile(r"(https?://[^\s]+|www\.[^\s]+|\b(?:bit\.ly|tinyurl\.com|cutt\.ly|rb\.gy|is\.gd)/[^\s]+)", re.I)
SENSITIVE_ASK = re.compile(r"\b(share|send|enter|reply|provide|give|confirm|submit)\b.{0,25}\b(otp|pin|cvv|password|"
                           r"bank (?:account|details)|account number|card number)\b", re.I)
URGENCY = re.compile(r"\b(urgent|immediately|today|within 24 hours|final notice|last chance|expire|blocked|"
                     r"suspended|disconnected|act now|limited time)\b", re.I)
MONEY_BAIT = re.compile(r"\b(won|winner|lottery|prize|reward|cashback|refund|guaranteed|free|giveaway|claim)\b", re.I)


FILLER = {"the", "and", "you", "your", "dear", "for", "are", "this", "that", "with", "have", "has", "our", "now",
          "will", "from", "can", "not", "was", "all", "any", "hello", "user", "customer"}


def categorize(score):
    if score >= 75:
        return "Critical"
    if score >= 50:
        return "High"
    if score >= 25:
        return "Medium"
    return "Low"


def _load(name):
    if name not in _cache:
        path = MODELS / f"{name}_model.joblib"
        if not path.exists():  # first run: train automatically
            from src.train import train_all
            train_all()
        _cache[name] = joblib.load(path)
    return _cache[name]


def _result(kind, text, score, prob, reasons, extra=None):
    score = int(max(0, min(100, round(score))))
    cat = categorize(score)
    if reasons and cat != "Low":
        explanation = f"{LEADS[cat]} Main reasons: " + "; ".join(reasons[:4]) + "."
    else:
        explanation = LEADS[cat]
    res = {"type": kind, "input": text, "risk_score": score, "risk_category": cat,
           "ml_probability": round(float(prob), 3), "reasons": reasons, "explanation": explanation,
           "advice": ADVICE[cat]}
    if extra:
        res.update(extra)
    return res


def analyze_url(url):
    url = str(url).strip()
    if not url:
        raise ValueError("Please enter a URL.")
    prob = _load("url").predict_proba([url])[0][1]
    pts, why = url_rule_flags(url)
    _, parsed, host = parse(url)
    trusted = is_trusted(host) and "@" not in parsed.netloc
    # well-known domains: trust the ML score much less (it can be wrong on short, famous URLs)
    score = (0.1 if trusted else 0.6) * prob * 100 + 0.8 * pts
    reasons = list(why)
    if prob >= 0.6 and not reasons:
        reasons.append("its overall pattern looks like known malicious links")
    return _result("url", url, score, prob, reasons)


def _top_terms(model, text, k=4):
    vec, clf = model.named_steps["tfidf"], model.named_steps["clf"]
    X = vec.transform([text])
    contrib = X.multiply(clf.coef_[0]).tocoo()
    names = vec.get_feature_names_out()
    scored = sorted(zip(contrib.data, contrib.col), reverse=True)
    out = []
    for v, c in scored:
        words = names[c].split()
        if v <= 0 or any(w in FILLER for w in words) or any(len(w) < 3 for w in words):
            continue  # skip filler words like "and", "your", "dear"
        out.append(names[c])
        if len(out) == k:
            break
    return out


def analyze_message(text):
    text = str(text).strip()
    if not text:
        raise ValueError("Please enter a message.")
    model = _load("message")
    prob = model.predict_proba([text])[0][1]
    pts, reasons = 0, []

    if SENSITIVE_ASK.search(text):
        pts += 15
        reasons.append("it asks you to share a secret (OTP, PIN, password or bank details)")
    if URGENCY.search(text):
        pts += 8
        reasons.append("it creates fear or urgency")
    if MONEY_BAIT.search(text):
        pts += 8
        reasons.append("it offers money, prizes or refunds")

    links = [u.rstrip(".,;)") for u in URL_RE.findall(text)]
    url_results = [analyze_url(u) for u in links[:5]]
    bonus = 0
    if links:
        pts += 7
        worst = max(url_results, key=lambda r: r["risk_score"])
        if worst["risk_score"] >= 50:
            bonus = 15
            reasons.append(f"it contains a risky link ({worst['input'][:40]}...)")
        elif worst["risk_score"] >= 25:
            bonus = 6
            reasons.append("it contains a link that looks slightly suspicious")

    if prob >= 0.4:
        terms = _top_terms(model, text)
        if terms:
            reasons.insert(0, "it uses words common in scam messages (" + ", ".join(f"'{t}'" for t in terms) + ")")

    score = 0.7 * prob * 100 + 0.8 * min(30, pts) + bonus
    return _result("message", text, score, prob, reasons,
                   {"links_found": [{"url": r["input"], "risk_category": r["risk_category"],
                                     "risk_score": r["risk_score"]} for r in url_results]})
