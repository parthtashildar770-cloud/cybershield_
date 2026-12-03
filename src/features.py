"""Hand-made URL features + rule checks (used with TF-IDF and for explanations)."""
import re
from urllib.parse import urlparse

import numpy as np

SUSPICIOUS_WORDS = ["login", "signin", "verify", "update", "secure", "account", "bank", "free", "win", "password",
                    "confirm", "kyc", "refund", "reward", "claim", "suspend", "unlock"]
RISKY_TLDS = {"xyz", "top", "tk", "ml", "ga", "gq", "cf", "click", "site", "online", "info", "cfd", "buzz", "work",
              "support", "zip"}
SHORTENERS = {"bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "is.gd", "goo.gl", "ow.ly", "shorturl.at"}

# brand keyword -> official registered domains
OFFICIAL = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "sbi.bank.in"},
    "hdfc": {"hdfcbank.com"},
    "icici": {"icicibank.com"},
    "paytm": {"paytm.com"},
    "amazon": {"amazon.in", "amazon.com"},
    "flipkart": {"flipkart.com"},
    "paypal": {"paypal.com"},
    "netflix": {"netflix.com"},
    "irctc": {"irctc.co.in"},
    "google": {"google.com", "google.co.in", "googleapis.com"},
    "facebook": {"facebook.com"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com"},
}
LOOKALIKE = str.maketrans({"0": "o", "1": "l", "3": "e", "5": "s", "$": "s", "@": "a"})
FEATURE_NAMES = ["length", "host_len", "dots", "hyphens", "host_digits", "is_ip", "has_at", "explicit_http",
                 "subdomains", "susp_words", "risky_tld", "shortener", "punycode", "path_len", "query_params",
                 "has_port", "digit_ratio"]


def url_text(url):
    """Canonical text used by the ML model: lowercase, no scheme (http/https) and no leading 'www.'.
    Real datasets often write safe URLs without a scheme and bad ones with it, so the model must not see it."""
    u = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://", "", str(url).strip().lower())
    return re.sub(r"^www\d*\.", "", u)


def host_only(url):
    """'github.com/user/repo?x=1' -> 'github.com'"""
    return re.split(r"[/?#]", url_text(url), maxsplit=1)[0]


def normalize(url):
    return "https://" + url_text(url)


def parse(url):
    n = normalize(url)
    p = urlparse(n)
    host = (p.hostname or "").lower()
    return n, p, host


def registered_domain(host):
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "ac", "gov", "org", "com", "net"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def is_ip(host):
    return bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))


TRUSTED_DOMAINS = {
    "google.com", "google.co.in", "youtube.com", "github.com", "gitlab.com", "stackoverflow.com", "wikipedia.org",
    "microsoft.com", "live.com", "office.com", "apple.com", "amazon.com", "amazon.in", "flipkart.com", "myntra.com",
    "facebook.com", "instagram.com", "whatsapp.com", "twitter.com", "x.com", "linkedin.com", "reddit.com",
    "netflix.com", "paypal.com", "python.org", "kaggle.com", "openai.com", "anthropic.com", "claude.ai",
    "example.com", "example.org", "example.net", "sbi.co.in", "onlinesbi.sbi", "hdfcbank.com", "icicibank.com",
    "axisbank.com", "kotak.com", "irctc.co.in", "paytm.com", "phonepe.com", "swiggy.com", "zomato.com",
    "vtu.ac.in", "nptel.ac.in", "geeksforgeeks.org", "w3schools.com", "coursera.org", "bbc.com", "thehindu.com",
}


def is_trusted(host):
    """Well-known domain (checked on the real registered domain, so 'google.com.evil.xyz' is NOT trusted)."""
    if not host or is_ip(host):
        return False
    return registered_domain(host) in TRUSTED_DOMAINS or host.endswith((".gov.in", ".nic.in", ".ac.in", ".edu", ".gov"))


def one_url_features(url, for_model=False):
    n, p, host = parse(url)
    low = n.lower()
    tld = host.split(".")[-1] if "." in host else ""
    return [
        len(n), len(host), host.count("."), host.count("-"), sum(c.isdigit() for c in host), int(is_ip(host)),
        int("@" in p.netloc), 0 if for_model else int(str(url).strip().lower().startswith("http://")),
        max(0, host.count(".") - 1), sum(w in low for w in SUSPICIOUS_WORDS), int(tld in RISKY_TLDS),
        int(registered_domain(host) in SHORTENERS), int("xn--" in host), len(p.path), p.query.count("="),
        int(p.port is not None), sum(c.isdigit() for c in n) / max(1, len(n)),
    ]


def url_features(urls):
    """Used inside the sklearn pipeline (must stay a module-level function)."""
    return np.array([one_url_features(u, for_model=True) for u in urls], dtype=float)


def url_rule_flags(url):
    """Returns (points, reasons): simple rules that give a human-readable explanation."""
    n, p, host = parse(url)
    f = dict(zip(FEATURE_NAMES, one_url_features(url)))
    pts, why = 0, []

    def add(points, text):
        nonlocal pts
        pts += points
        why.append(text)

    if f["is_ip"]:
        add(25, "it uses a raw IP address instead of a normal website name")
    if f["has_at"]:
        add(20, "it contains '@', a trick used to hide the real destination")
    if f["shortener"]:
        add(15, "it is a shortened link, so the real site is hidden")
    if f["punycode"]:
        add(20, "its name uses look-alike (punycode) characters")
    if f["risky_tld"]:
        add(12, "it ends with a domain type often used in scams")
    if f["explicit_http"]:
        add(8, "it does not use secure HTTPS")
    if f["hyphens"] >= 2:
        add(10, "its domain name has many hyphens")
    if f["susp_words"] >= 2:
        add(12, "it has several scam-style words (login, verify, update...)")
    if f["subdomains"] >= 3:
        add(12, "it has too many sub-domains")
    if f["length"] > 100:
        add(8, "the link is unusually long")
    reg = registered_domain(host)
    norm_host = host.translate(LOOKALIKE)
    for brand, official in OFFICIAL.items():
        if brand in norm_host and reg not in official and not is_ip(host):
            add(25, f"it pretends to be '{brand}' but is not the official {brand} website")
            break
    return pts, why
