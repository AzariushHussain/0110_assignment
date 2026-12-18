from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from .config import get_settings


@lru_cache
def get_engine():
    url = get_settings().database_url
    if url.startswith(("postgres://", "postgresql://")):
        url = "postgresql+psycopg://" + url.split("://", 1)[1]
    return create_engine(url, pool_pre_ping=True)


def get_session():
    with Session(get_engine(), expire_on_commit=False) as session:
        yield session
