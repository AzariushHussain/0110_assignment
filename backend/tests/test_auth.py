"""Black-box tests for the planned bearer-token API. See tests/README.md."""
import json
import os
import unittest
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen


@unittest.skipUnless(os.getenv("AUTH_TEST_CONFIG"), "Set AUTH_TEST_CONFIG for login API tests")
class AuthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.environ["AUTH_TEST_CONFIG"], encoding="utf-8") as file:
            config = json.load(file)
        cls.url = config["url"].rstrip("/")
        cls.accounts = config["accounts"]
        cls.disabled = config["disabled"]
        if {a["role"] for a in cls.accounts} != {"client", "studio"}:
            raise ValueError("Both client and studio fixtures are required")
        for role in ("client", "studio"):
            accounts = [a for a in cls.accounts if a["role"] == role]
            if len({a["id"] for a in accounts}) < 2:
                raise ValueError("Use two distinct accounts per role")

    def api(self, path, *, body=None, token=None, expected=200):
        headers = {"Accept": "application/json"}
        if token is not None:
            headers["Authorization"] = f"Bearer {token}"
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        try:
            response = urlopen(Request(self.url + path, data, headers), timeout=5)
        except HTTPError as error:
            response = error
        with response:
            self.assertEqual(response.status, expected, path)
            raw = response.read()
        self.assertNotIn(b'"password_hash"', raw)
        self.assertNotIn(b'"password"', raw)
        return json.loads(raw) if raw else None

    def login(self, account, *, expected=200, **changes):
        body = {key: account[key] for key in ("role", "email", "password")}
        body.update(changes)
        return self.api("/auth/login", body=body, expected=expected)

    def token_for(self, account):
        result = self.login(account)
        self.assertEqual(result["token_type"].lower(), "bearer")
        token = result["access_token"]
        self.assertIsInstance(token, str)
        self.assertTrue(token)
        return token

    def test_login_identity_and_last_login(self):
        for account in self.accounts:
            with self.subTest(role=account["role"], account_id=account["id"]):
                before = datetime.now(timezone.utc)
                token = self.token_for(account)
                profile = self.api("/auth/me", token=token)
                for key in ("id", "role", "email"):
                    self.assertEqual(profile[key], account[key])
                stamp = datetime.fromisoformat(profile["last_login_at"])
                self.assertLessEqual(before, stamp)
                self.assertLessEqual(stamp, datetime.now(timezone.utc))
                self.login(account, expected=401, password=account["password"] + "-wrong")
                again = self.api("/auth/me", token=token)
                self.assertEqual(again["last_login_at"], profile["last_login_at"])

    def test_disabled_account_cannot_login(self):
        self.login(self.disabled, expected=401)

    def test_missing_and_invalid_tokens(self):
        token = self.token_for(self.accounts[0])
        tampered = ("x" if token[0] != "x" else "y") + token[1:]
        for path in ("/auth/me", "/inquiries", f"/inquiries/{self.accounts[0]['inquiry_id']}"):
            for invalid in (None, "invalid", tampered):
                with self.subTest(path=path, missing=invalid is None):
                    self.api(path, token=invalid, expected=401)

    def test_token_limits_list_and_detail_to_own_inquiries(self):
        for account in self.accounts:
            role = account["role"]
            with self.subTest(role=role, account_id=account["id"]):
                other = next(a for a in self.accounts if a["role"] == role
                             and a["inquiry_id"] != account["inquiry_id"])
                token = self.token_for(account)
                own = account["inquiry_id"]
                listing = self.api("/inquiries", token=token)
                self.assertEqual([row["id"] for row in listing], [own])
                detail = self.api(f"/inquiries/{own}", token=token)
                self.assertEqual(detail["id"], own)
                self.api(f"/inquiries/{other['inquiry_id']}", token=token, expected=404)
                spoofed = self.api(f"/inquiries?{role}_id={other['id']}", token=token)
                self.assertEqual(spoofed, listing)
                if role == "studio":
                    client = next(a for a in self.accounts if a["role"] == "client"
                                  and a["inquiry_id"] == own)
                    for value in (client["email"], client["phone"]):
                        self.assertNotIn(value, json.dumps([listing, detail]))
