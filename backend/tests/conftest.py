import json
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema

from backend.core.database import get_engine, get_session
from backend.main import app
from backend.models import Client, Inquiry, ProjectType, Studio
from backend.services.auth import hasher

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def database():
    with pytest.MonkeyPatch.context() as env:
        env.setenv("APP_ENV", "test")
        env.setenv("JWT_SECRET", uuid4().hex)
        engine = get_engine()
        with engine.connect() as conn:
            yield from migrated_schema(conn)
        engine.dispose()


def migrated_schema(conn):
    schema = "test_" + uuid4().hex
    # PostgreSQL rolls back the schema itself, even on disconnect.
    transaction = conn.begin()
    try:
        conn.execute(CreateSchema(schema))
        conn.exec_driver_sql(f"SET LOCAL search_path TO {schema}")
        cfg = Config(str(ROOT / "alembic.ini"))
        cfg.set_main_option("script_location", str(ROOT / "alembic"))
        cfg.set_main_option("path_separator", "os")
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")
        yield conn
    finally:
        transaction.rollback()
        assert conn.exec_driver_sql("SELECT to_regnamespace(%s)", (schema,)).scalar() is None


@pytest.fixture
def db(database):
    # Application commits release inner savepoints only.
    savepoint = database.begin_nested()
    try:
        with Session(database, join_transaction_mode="create_savepoint") as session:
            yield session
    finally:
        savepoint.rollback()


@pytest.fixture
def accounts(db):
    config = json.loads(Path(__file__).with_name("auth.example.json").read_text())
    for account in [*config["accounts"], config["disabled"]]:
        fields = dict(name="Fixture", email=account["email"],
                      password_hash=hasher.hash(account["password"]),
                      is_active=account is not config["disabled"])
        if account["role"] == "client":
            row = Client(**fields, phone=account.get("phone", "0000000000"))
        else:
            row = Studio(**fields, minimum_budget=100, project_types=[ProjectType.RESIDENTIAL])
        db.add(row)
        db.flush()
        account["id"] = row.id

    clients = {a["inquiry_id"]: a for a in config["accounts"] if a["role"] == "client"}
    for studio in config["accounts"]:
        if studio["role"] == "studio":
            client = clients[studio["inquiry_id"]]
            inquiry = Inquiry(client_id=client["id"], studio_id=studio["id"],
                              project_type=ProjectType.RESIDENTIAL, city="Pune",
                              budget=100, timeline="June", description="Test brief")
            db.add(inquiry)
            db.flush()
            client["inquiry_id"] = studio["inquiry_id"] = inquiry.id
    db.commit()
    return config


@pytest.fixture
def client(db, monkeypatch):
    def test_session():
        with Session(db.bind, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
            yield session

    monkeypatch.setitem(app.dependency_overrides, get_session, test_session)
    with TestClient(app, base_url="https://testserver") as http:
        yield http
