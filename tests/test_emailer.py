import os
import unittest
from unittest.mock import patch

from paper_radar.emailer import send


class FakeSMTP:
    login_args = None

    def __init__(self, host, port, timeout):
        self.host = host

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def starttls(self):
        pass

    def login(self, username, password):
        FakeSMTP.login_args = (username, password)

    def send_message(self, message):
        pass


class EmailTests(unittest.TestCase):
    def test_app_password_whitespace_is_removed(self):
        values = {
            "SMTP_HOST": "smtp.gmail.com",
            "SMTP_USERNAME": "sender@example.com",
            "SMTP_PASSWORD": "abcd efgh\nijkl mnop",
            "DIGEST_FROM": "sender@example.com",
        }
        with patch.dict(os.environ, values, clear=True), patch(
            "paper_radar.emailer.smtplib.SMTP", FakeSMTP
        ):
            self.assertTrue(send("Subject", "<p>Digest</p>", "to@example.com"))
        self.assertEqual(
            FakeSMTP.login_args,
            ("sender@example.com", "abcdefghijklmnop"),
        )


if __name__ == "__main__":
    unittest.main()
