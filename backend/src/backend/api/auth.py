from fastapi import APIRouter

from backend.schemas.auth import Login, Profile, Token
from backend.services import auth

from .dependencies import Database, User, unauthorized

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(data: Login, db: Database) -> Token:
    token = auth.login(db, data)
    if not token:
        raise unauthorized()
    return token


@router.get("/me")
def me(user: User) -> Profile:
    return user
