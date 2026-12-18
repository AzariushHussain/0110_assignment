import pytest
from pydantic import ValidationError

from backend.core.config import Settings


@pytest.mark.parametrize("value", [None, "", "  "])
def test_database_url_required(monkeypatch, value):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if value is not None:
        monkeypatch.setenv("DATABASE_URL", value)
    with pytest.raises(ValidationError, match="DATABASE_URL is required"):
        Settings(_env_file=None)


def test_database_url_from_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    path = tmp_path / ".env"
    path.write_text("DATABASE_URL=postgres://localhost/demo")
    assert Settings(_env_file=path).database_url == "postgresql+psycopg://localhost/demo"
