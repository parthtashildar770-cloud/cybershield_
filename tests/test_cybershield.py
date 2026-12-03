"""Run from the project root:  python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.predict import analyze_message, analyze_url, categorize  # noqa: E402

HIGH = {"High", "Critical"}


class TestCategories(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual([categorize(s) for s in (0, 24, 25, 49, 50, 74, 75, 100)],
                         ["Low", "Low", "Medium", "Medium", "High", "High", "Critical", "Critical"])


class TestUrls(unittest.TestCase):
    def test_safe(self):
        for u in ["https://www.google.com/", "https://github.com/features", "https://www.irctc.co.in/nget/train-search",
                  "https://accounts.google.com/signin", "wikipedia.org/wiki/Cyber_security"]:
            self.assertEqual(analyze_url(u)["risk_category"], "Low", u)

    def test_malicious(self):
        for u in ["http://sbi-secure-login.xyz/verify", "http://192.168.4.5/paytm/login.php?id=2291",
                  "http://www.amaz0n-verify.com/account/confirm", "http://google.com@secure-update-kyc.top/login"]:
            self.assertIn(analyze_url(u)["risk_category"], HIGH, u)

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze_url("   ")


class TestMessages(unittest.TestCase):
    def test_scams(self):
        for m in ["URGENT: Your SBI account has been suspended. Verify KYC at http://sbi-secure-login.xyz/verify",
                  "Share your OTP with our executive to get your refund of Rs 5000.",
                  "Congratulations! You won a lottery of Rs 100000. Claim now https://bit.ly/3xYz9a"]:
            self.assertIn(analyze_message(m)["risk_category"], HIGH, m)

    def test_safe(self):
        for m in ["Hey, are we meeting for the mini project review at 5 pm?",
                  "Your OTP for HDFC login is 482913. Do not share it with anyone.",
                  "Here is the project repo: https://github.com/team/mini-project"]:
            self.assertEqual(analyze_message(m)["risk_category"], "Low", m)

    def test_result_has_explanation(self):
        r = analyze_message("URGENT: verify your KYC at http://hdfc-update.top/login or account will be blocked")
        self.assertTrue(r["explanation"] and r["advice"])
        self.assertTrue(r["links_found"])


if __name__ == "__main__":
    unittest.main()
