from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, insert, select
from sqlalchemy.exc import InvalidRequestError

from backend.models import Client, Inquiry, Message, ProjectType, Sender, Studio


class TestInbox:
    @pytest.fixture(autouse=True)
    def setup_inbox(self, db):
        self.db = db
        self.studio = Studio(
            name="North", email="north@example.org", password_hash="test-only",
            minimum_budget=100, project_types=[ProjectType.RESIDENTIAL],
        )
        self.client = Client(
            name="Alex", email="alex@example.org", phone="1234567890",
            password_hash="test-only",
        )

    def brief(self, budget=100, kind=ProjectType.RESIDENTIAL):
        inquiry = Inquiry(studio=self.studio, client=self.client, city="Pune",
                          timeline="June", description="Renovation",
                          budget=budget, project_type=kind)
        self.db.add(inquiry)
        self.db.flush()
        return inquiry

    def test_criteria_flag_without_blocking_delivery(self):
        briefs = [self.brief(99), self.brief(), self.brief(101),
                  self.brief(101, ProjectType.INDUSTRIAL)]
        self.db.expire_all()
        assert [b.outside_criteria for b in briefs] == [True, False, False, True]

    def test_consent_is_inquiry_and_studio_specific(self):
        first, second = self.brief(), self.brief()
        studio_id = self.studio.id
        query = Inquiry.shared_contact(first.id, studio_id)
        assert self.db.execute(query).one_or_none() is None
        first.contact_shared_at = datetime.now(timezone.utc)
        self.db.flush()
        self.db.expire_all()
        assert tuple(self.db.execute(query).one()) == ("alex@example.org", "1234567890")
        for stmt in (Inquiry.shared_contact(second.id, studio_id),
                     Inquiry.shared_contact(first.id, studio_id + 1)):
            assert self.db.execute(stmt).one_or_none() is None
        for field in ("phone", "email"):
            with pytest.raises(InvalidRequestError):
                getattr(second.client, field)

    def test_clearing_contact_shared_at_hides_contact_from_studio(self):
        inquiry = self.brief()
        query = Inquiry.shared_contact(inquiry.id, self.studio.id)
        inquiry.contact_shared_at = datetime.now(timezone.utc)
        self.db.flush()
        assert tuple(self.db.execute(query).one()) == ("alex@example.org", "1234567890")

        inquiry.contact_shared_at = None
        self.db.flush()
        assert self.db.execute(query).one_or_none() is None

    def test_first_reply_and_rolling_median(self):
        first, second, unanswered, old = [self.brief() for _ in range(4)]
        first.created_at -= timedelta(hours=2)
        second.created_at -= timedelta(hours=2)
        old.created_at -= timedelta(days=31)
        self.db.flush()
        query = Inquiry.median_first_reply(self.studio.id)
        self.db.add(Message(inquiry=unanswered, sender=Sender.CLIENT, body="Hello"))
        self.db.flush()
        assert self.db.scalar(query) is None
        for brief, minutes in [(first, 10), (first, 90), (second, 20), (old, 60)]:
            self.db.add(Message(
                inquiry=brief, sender=Sender.STUDIO, body="Reply",
                created_at=brief.created_at + timedelta(minutes=minutes),
            ))
            self.db.flush()
        self.db.refresh(first)
        assert first.first_replied_at - first.created_at == timedelta(minutes=10)
        assert self.db.scalar(query) == timedelta(minutes=15)

    def test_median_returns_one_result_for_3000_inquiries_per_studio(self):
        other = Studio(
            name="South", email="south@example.org", password_hash="test-only",
            minimum_budget=100, project_types=[ProjectType.RESIDENTIAL],
        )
        self.db.add_all([self.client, self.studio, other])
        self.db.flush()
        now = self.db.scalar(select(func.now()))
        for studio, offset in [(self.studio, 0), (other, 600)]:
            rows = []
            for day in range(1, 31):
                submitted = now - timedelta(days=day)
                for seconds in range(1, 101):
                    rows.append(dict(
                        studio_id=studio.id, client_id=self.client.id,
                        project_type=ProjectType.RESIDENTIAL, budget=100,
                        city="Pune", timeline="June", description="Renovation",
                        created_at=submitted,
                        first_replied_at=submitted + timedelta(seconds=offset + seconds),
                    ))
            self.db.execute(insert(Inquiry), rows)

        # Each studio has 30 copies of each duration, so average the middle pair.
        for studio, expected in [(self.studio, 50.5), (other, 650.5)]:
            result = self.db.execute(Inquiry.median_first_reply(studio.id))
            assert result.one() == (timedelta(seconds=expected),)

    def test_thread_order(self):
        brief = self.brief()
        brief.messages = [Message(sender=Sender.CLIENT, body="Hello"),
                          Message(sender=Sender.STUDIO, body="Welcome")]
        self.db.flush()
        self.db.expire_all()
        assert [m.body for m in brief.messages] == ["Hello", "Welcome"]
