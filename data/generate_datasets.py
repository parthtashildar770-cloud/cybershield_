"""Builds the two training datasets used by CyberShield.

    python data/generate_datasets.py

Outputs
    data/messages.csv  -> text,label   (label: 1 = scam/phishing, 0 = safe)
    data/urls.csv      -> url,label    (label: 1 = malicious,     0 = safe)

NOTE: these are SYNTHETIC datasets made from templates so the project runs
out-of-the-box. For better real-world accuracy, replace them with real data
that has the same columns, e.g.
    - UCI "SMS Spam Collection" (messages)
    - Kaggle "Malicious URLs dataset" / PhishTank exports (urls)
and run `python -m src.train` again.
"""
import csv
import random
from pathlib import Path

random.seed(42)
HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------- messages
BANKS = ["SBI", "HDFC", "ICICI", "Axis Bank", "Kotak", "PNB", "Paytm", "PhonePe"]
BRANDS = ["Amazon", "Flipkart", "Netflix", "Jio", "Airtel", "Google Pay", "Instagram"]
COURIERS = ["BlueDart", "DTDC", "India Post", "Delhivery", "FedEx"]
GIFTS = ["iPhone 15", "laptop", "smart TV", "Rs 500 voucher", "gold coin"]
EVIL_TLDS = ["xyz", "top", "tk", "ml", "click", "site", "online", "info", "cfd"]
TIMES = ["5 pm", "10 am", "2:30 pm", "tomorrow morning", "4 pm today", "11 am"]
GOOD_LINKS = ["https://github.com/team/mini-project", "https://docs.google.com/document/d/1AbC",
              "https://meet.google.com/abc-defg-hij", "https://www.vtu.ac.in/en/",
              "https://classroom.google.com/c/12345", "https://www.youtube.com/watch?v=dQw4w9"]


def rnd_word(n=6):
    return "".join(random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))


def evil_link():
    brand = random.choice(["sbi", "hdfc", "paytm", "amazon", "kyc", "refund", "claim", "delivery"])
    kind = random.randint(0, 3)
    if kind == 0:
        return f"http://{brand}-{random.choice(['secure','verify','update','login'])}.{random.choice(EVIL_TLDS)}/{rnd_word(5)}"
    if kind == 1:
        return f"https://bit.ly/{rnd_word(6)}"
    if kind == 2:
        return f"http://{random.randint(11,220)}.{random.randint(1,250)}.{random.randint(1,250)}.{random.randint(1,250)}/{brand}"
    return f"https://www.{brand}{random.randint(1,99)}-{rnd_word(4)}.{random.choice(EVIL_TLDS)}/login"


def fill(t):
    return t.format(
        bank=random.choice(BANKS), brand=random.choice(BRANDS), courier=random.choice(COURIERS),
        gift=random.choice(GIFTS), link=evil_link(), amt=random.choice([5000, 25000, 50000, 100000, 500000]),
        small=random.choice([49, 99, 199, 499, 1250, 2300]), phone="+91" + str(random.randint(7000000000, 9999999999)),
        time=random.choice(TIMES), otp=random.randint(100000, 999999), n4=random.randint(1000, 9999),
        good=random.choice(GOOD_LINKS))


SCAM = [
    "URGENT: Your {bank} account has been suspended. Verify your KYC immediately at {link} to avoid permanent block.",
    "Congratulations! You have won Rs {amt} in the {brand} lucky draw. Claim your prize now: {link}",
    "Dear customer, your {bank} debit card will be blocked today. Update your PAN details here {link}",
    "Share your OTP with our executive to receive your refund of Rs {amt}.",
    "Work from home job! Earn Rs {small} per day by liking videos. Message us on WhatsApp {phone}",
    "Your {courier} parcel is on hold because of unpaid customs fee of Rs {small}. Pay now {link}",
    "Your electricity will be disconnected tonight at 9:30 PM. Call {phone} immediately to update your bill.",
    "Final notice: income tax refund of Rs {amt} approved. Submit your bank details at {link}",
    "Free {gift} for the first 100 users! Limited time offer. Click {link} to claim now!!!",
    "Sorry, I accidentally sent Rs {amt} to your UPI. Please return it, enter your UPI PIN to accept the request.",
    "Your {brand} account is locked due to suspicious login. Confirm your password at {link}",
    "Invest Rs {small} and get Rs {amt} in 24 hours, guaranteed returns. Join our crypto group {link}",
    "{bank} ALERT: unusual activity detected. Your account will be closed in 24 hours. Login at {link}",
    "You are selected for a {gift} giveaway. Pay Rs {small} delivery charge to receive it. {link}",
    "Dear user your SIM will be deactivated today. Complete eKYC now {link} or call {phone}",
    "Loan approved Rs {amt} without documents! Pay processing fee Rs {small} to get it instantly. {link}",
    "Your {bank} credit card reward points worth Rs {small} will expire today. Redeem now {link}",
    "Lottery winner! Send your bank account number and CVV to claim Rs {amt}.",
]
SAFE = [
    "Hey, are we meeting for the mini project review at {time}?",
    "Your OTP for {bank} login is {otp}. Do not share it with anyone.",
    "Your {courier} parcel is out for delivery today. You can track it in the official app.",
    "Reminder: lab record submission is due on Monday.",
    "Rs {small} debited from A/c XX{n4} via UPI. If this was not you, call the helpline printed on your card.",
    "Mom: dinner at 8, don't be late.",
    "The meeting is moved to {time}. Please join using the link in the group: {good}",
    "Thanks for your order from {brand}. Your invoice is available in the app under My Orders.",
    "Happy birthday! Let's celebrate this weekend.",
    "Your electricity bill of Rs {small} is generated. Pay through the official app before the due date.",
    "Can you send me the DBMS notes? I will return your book tomorrow.",
    "Salary of Rs {amt} credited to your account XX{n4}.",
    "Your appointment is confirmed for {time}.",
    "Here is the project repo link: {good}",
    "Please check the college portal for the exam timetable, it was updated today.",
    "Don't forget to bring your ID card for the exam. All the best!",
    "Your {bank} statement for this month is ready. Log in to the official app to view it.",
    "Lunch at the canteen at {time}? I will save you a seat.",
    "Thank you for registering for the hackathon. We will email the schedule soon.",
    "Your account password was changed successfully. If this wasn't you, contact support through the official website.",
    "Team, please review the pull request before {time}. Link: {good}",
    "Package delivered. Rate your experience in the app.",
]
PREFIX_SCAM = ["", "", "Dear user, ", "Alert! ", "Hello, ", "Important: ", "Attention: "]
PREFIX_SAFE = ["", "", "", "Hi, ", "Hello, ", "FYI: "]


def make_messages(n_each=450):
    rows, seen = [], set()
    for label, templates, prefixes in ((1, SCAM, PREFIX_SCAM), (0, SAFE, PREFIX_SAFE)):
        count, tries = 0, 0
        while count < n_each and tries < n_each * 30:
            tries += 1
            text = random.choice(prefixes) + fill(random.choice(templates))
            r = random.random()
            if r < 0.2:
                text = text.lower()
            elif r < 0.25 and label == 1:
                text = text.upper()
            if text in seen:
                continue
            seen.add(text)
            rows.append((text, label))
            count += 1
    random.shuffle(rows)
    return rows


# -------------------------------------------------------------------- urls
SAFE_DOMAINS = [
    "google.com", "github.com", "wikipedia.org", "amazon.in", "flipkart.com", "sbi.co.in", "onlinesbi.sbi",
    "hdfcbank.com", "icicibank.com", "irctc.co.in", "vtu.ac.in", "youtube.com", "linkedin.com", "microsoft.com",
    "stackoverflow.com", "python.org", "paytm.com", "netflix.com", "instagram.com", "facebook.com", "whatsapp.com",
    "paypal.com", "nptel.ac.in", "geeksforgeeks.org", "coursera.org", "swiggy.com", "zomato.com", "bbc.com",
    "thehindu.com", "indiatimes.com", "apple.com", "openai.com", "anthropic.com", "kaggle.com", "w3schools.com",
]
SAFE_PATHS = ["", "/", "/login", "/signin", "/account/orders", "/products/item-{n}", "/search?q=laptop",
              "/wiki/Cyber_security", "/in/jobs", "/courses/python-basics", "/help/contact", "/watch?v=abc{n}",
              "/user/profile", "/settings/security", "/pricing", "/blog/2024/{n}/how-to-learn"]
SAFE_SUB = ["", "", "www.", "www.", "accounts.", "mail.", "support.", "docs.", "m."]
BRANDS_U = ["sbi", "hdfc", "icici", "paytm", "amazon", "flipkart", "paypal", "netflix", "irctc", "google",
            "facebook", "instagram", "whatsapp"]
KW = ["secure-login", "verify", "update-kyc", "account-verify", "support", "login-secure", "refund", "rewards"]
TYPO = {"amazon": "amaz0n", "google": "g00gle", "paypal": "paypa1", "facebook": "faceb00k", "flipkart": "flipkrat",
        "netflix": "netfl1x", "instagram": "1nstagram", "whatsapp": "whatsap", "paytm": "paytrn"}
BAD_TLDS = ["xyz", "top", "tk", "ml", "click", "site", "online", "info", "cfd", "ga", "gq", "buzz"]
SHORT = ["bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "is.gd"]


def safe_url():
    scheme = "https" if random.random() < 0.94 else "http"
    p = random.choice(SAFE_PATHS).format(n=random.randint(1, 9999))
    return f"{scheme}://{random.choice(SAFE_SUB)}{random.choice(SAFE_DOMAINS)}{p}"


def bad_url():
    b, k, tld = random.choice(BRANDS_U), random.choice(KW), random.choice(BAD_TLDS)
    scheme = "http" if random.random() < 0.7 else "https"
    n = random.randint(1, 9999)
    kind = random.randint(0, 8)
    if kind == 0:
        return f"{scheme}://{b}-{k}.{tld}/{random.choice(['login','verify','index.php'])}"
    if kind == 1:
        return f"{scheme}://{b}.{k}.{rnd_word(7)}.{tld}/signin?id={n}"
    if kind == 2:
        ip = ".".join(str(random.randint(1, 250)) for _ in range(4))
        return f"http://{ip}/{b}/login.php?session={n}"
    if kind == 3:
        return f"{scheme}://www.{TYPO[b] if b in TYPO else b + '1'}.{random.choice(['com','net','co','in'])}/verify/account"
    if kind == 4:
        return f"https://{random.choice(SHORT)}/{rnd_word(6)}"
    if kind == 5:
        return f"http://{random.choice(SAFE_DOMAINS)}@{b}-{rnd_word(5)}.{tld}/login"
    if kind == 6:
        return f"http://xn--{rnd_word(4)}-{rnd_word(3)}.com/{b}/verify"
    if kind == 7:
        return f"{scheme}://secure-{b}{n}.{tld}/update/password?user={n}&token={rnd_word(12)}&redirect=http://{rnd_word(6)}.{tld}"
    return f"{scheme}://{b}-{rnd_word(4)}-{rnd_word(4)}.{random.choice(['com','net','org'])}/account/{k}/confirm"


def make_urls(n_each=450):
    rows, seen = [], set()
    for label, fn in ((0, safe_url), (1, bad_url)):
        c, tries = 0, 0
        while c < n_each and tries < n_each * 40:
            tries += 1
            u = fn()
            if u in seen:
                continue
            seen.add(u)
            rows.append((u, label))
            c += 1
    random.shuffle(rows)
    return rows


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path.name}: {len(rows)} rows")


if __name__ == "__main__":
    write(HERE / "messages.csv", ["text", "label"], make_messages())
    write(HERE / "urls.csv", ["url", "label"], make_urls())
