import json
from datetime import datetime, timezone

import pytest


class TestAuth:
    @pytest.fixture(autouse=True)
    def setup_accounts(self, client, accounts, subtests):
        self.client = client
        self.accounts = accounts["accounts"]
        self.disabled = accounts["disabled"]
        self.subtests = subtests

    def api(self, path, *, body=None, token=None, method=None, expected=200):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        method = method or ("POST" if body is not None else "GET")
        response = self.client.request(method, path, json=body, headers=headers)
        assert response.status_code == expected, path
        assert b'"password_hash"' not in response.content
        assert b'"password"' not in response.content
        return response.json()

    def login(self, account, *, expected=200, **changes):
        body = {key: account[key] for key in ("role", "email", "password")}
        body.update(changes)
        return self.api("/auth/login", body=body, expected=expected)

    def token_for(self, account):
        result = self.login(account)
        assert result["token_type"].lower() == "bearer"
        token = result["access_token"]
        assert isinstance(token, str)
        assert token
        return token

    def test_login_identity_and_last_login(self):
        for account in self.accounts:
            with self.subtests.test(role=account["role"], account_id=account["id"]):
                before = datetime.now(timezone.utc)
                token = self.token_for(account)
                profile = self.api("/auth/me", token=token)
                for key in ("id", "role", "email"):
                    assert profile[key] == account[key]
                stamp = datetime.fromisoformat(profile["last_login_at"])
                assert before <= stamp
                assert stamp <= datetime.now(timezone.utc)
                self.login(account, expected=401, password=account["password"] + "-wrong")
                again = self.api("/auth/me", token=token)
                assert again["last_login_at"] == profile["last_login_at"]

    def test_disabled_account_cannot_login(self):
        self.login(self.disabled, expected=401)

    def test_missing_and_invalid_tokens(self):
        token = self.token_for(self.accounts[0])
        tampered = ("x" if token[0] != "x" else "y") + token[1:]
        for path in ("/auth/me", "/inquiries", f"/inquiries/{self.accounts[0]['inquiry_id']}"):
            for invalid in (None, "invalid", tampered):
                with self.subtests.test(path=path, missing=invalid is None):
                    self.api(path, token=invalid, expected=401)

    def test_token_limits_list_and_detail_to_own_inquiries(self):
        for account in self.accounts:
            role = account["role"]
            with self.subtests.test(role=role, account_id=account["id"]):
                other = next(a for a in self.accounts if a["role"] == role
                             and a["inquiry_id"] != account["inquiry_id"])
                token = self.token_for(account)
                own = account["inquiry_id"]
                listing = self.api("/inquiries", token=token)
                assert [row["id"] for row in listing] == [own]
                detail = self.api(f"/inquiries/{own}", token=token)
                assert detail["id"] == own
                self.api(f"/inquiries/{other['inquiry_id']}", token=token, expected=404)
                spoofed = self.api(f"/inquiries?{role}_id={other['id']}", token=token)
                assert spoofed == listing
                if role == "studio":
                    client = next(a for a in self.accounts if a["role"] == "client"
                                  and a["inquiry_id"] == own)
                    for value in (client["email"], client["phone"]):
                        assert value not in json.dumps([listing, detail])

    def test_write_inquiry_and_share_contact(self):
        client = next(a for a in self.accounts if a["role"] == "client")
        studio, other = [a for a in self.accounts if a["role"] == "studio"][:2]
        owner = self.token_for(client)
        recipient = self.token_for(studio)
        outsider = self.token_for(other)
        brief = dict(studio_id=studio["id"], project_type="residential", city="Pune",
                     timeline="June", description="Renovation", budget=100)
        self.api("/inquiries", token=recipient, body=brief, expected=403)
        inquiry = self.api("/inquiries", token=owner, body=brief, expected=201)
        path = f"/inquiries/{inquiry['id']}"
        assert self.api(path, token=recipient)["contact"] is None
        messages = path + "/messages"
        self.api(messages, token=outsider, body={"body": "Hello"}, expected=404)
        self.api(messages, token=owner, body={"body": "  "}, expected=422)
        self.api(messages, token=owner, body={"body": "Hello", "sender": "studio"}, expected=201)
        self.api(messages, token=recipient, body={"body": "Welcome"}, expected=201)
        detail = self.api(path, token=owner)
        assert [m["sender"] for m in detail["messages"]] == ["client", "studio"]
        assert detail["status"] == "replied"
        assert detail["first_replied_at"] is not None
        stats = self.api("/inquiries/reply-stats", token=recipient)
        assert stats["median_seconds"] is not None
        self.api(path + "/share-contact", token=recipient, body={}, expected=403)
        self.api(path + "/share-contact", token=owner, body={})
        self.api(path, token=outsider, expected=404)
        contact = self.api(path, token=recipient)["contact"]
        assert contact == {k: client[k] for k in ("email", "phone")}

        sharing = path + "/share-contact"
        other_client = next(a for a in self.accounts if a["role"] == "client" and a != client)
        self.api(sharing, token=recipient, method="DELETE", expected=403)
        self.api(sharing, token=self.token_for(other_client), method="DELETE", expected=404)
        assert self.api(path, token=recipient)["contact"] == contact
        revoked = self.api(sharing, token=owner, method="DELETE")
        assert revoked["contact_shared_at"] is None
        detail = self.api(path, token=recipient)
        assert detail["contact_shared_at"] is None
        assert detail["contact"] is None
        payload = json.dumps(detail)
        assert client["email"] not in payload
        assert client["phone"] not in payload
        assert self.api(sharing, token=owner, method="DELETE")["contact_shared_at"] is None

        change = {"status": "proposal_sent"}
        self.api(path + "/status", token=owner, method="PATCH", body=change, expected=403)
        updated = self.api(path + "/status", token=recipient, method="PATCH", body=change)
        assert updated["status"] == "proposal_sent"
