import pytest
from sqlalchemy import func, select

from backend.models import Client, Inquiry, InquiryStatus, Message, ProjectType, Studio
from seed import seed


def test_studio_directory(db, client):
    assert client.get("/studios").json() == []
    db.add(Studio(name="Hidden", email="hidden@example.org", is_active=False,
                  password_hash="disabled", project_types=[], minimum_budget=0))
    seed(db, "demo")
    db.commit()
    response = client.get("/studios")
    assert response.status_code == 200
    rows = response.json()
    assert [row["name"] for row in rows] == ["Arc Practice", "Courtyard Studio", "North Works"]
    assert all(set(row) == {"id", "name", "project_types", "minimum_budget"} for row in rows)
    assert set(rows[0]["project_types"]) == {"healthcare", "institutional"}


def test_seed_and_refill(db, client):
    db.add(Client(name="Existing", email="existing@example.org", phone="000", password_hash="old"))
    seed(db, "initial")
    db.commit()
    old_ids = set(db.scalars(select(Client.id)))
    assert len(old_ids) == 3
    with pytest.raises(ValueError):
        seed(db, "duplicate")
    seed(db, "replacement", reset=True)
    db.commit()
    assert old_ids.isdisjoint(db.scalars(select(Client.id)))
    for model, count in [(Client, 2), (Studio, 3), (Inquiry, 6), (Message, 8)]:
        assert db.scalar(select(func.count()).select_from(model)) == count
    assert set(db.scalars(select(Inquiry.project_type))) == set(ProjectType)
    assert set(db.scalars(select(Inquiry.status))) == set(InquiryStatus)
    assert db.scalar(select(func.count()).select_from(Inquiry).where(
        Inquiry.first_replied_at.is_not(None))) == 4
    for role, email in [("studio", "arc@example.org"), ("client", "maya@example.org")]:
        response = client.post("/auth/login", json=dict(role=role, email=email, password="replacement"))
        assert response.status_code == 200


def test_failed_refill_preserves_data(db, monkeypatch):
    db.add(Client(name="Existing", email="existing@example.org", phone="000", password_hash="old"))
    db.commit()

    def fail_hash(self, password):
        raise RuntimeError("Simulated failure")

    monkeypatch.setattr("argon2.PasswordHasher.hash", fail_hash)
    with pytest.raises(RuntimeError, match="Simulated failure"), db.begin():
        seed(db, "replacement", reset=True)
    assert db.scalar(select(Client.email)) == "existing@example.org"
