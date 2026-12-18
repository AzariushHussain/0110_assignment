from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from backend.schemas.auth import Login, Profile, Token
from backend.services import auth

from .dependencies import Database, User, unauthorized

router = APIRouter(prefix="/auth", tags=["auth"])
COOKIE = "refresh_token"
COOKIE_OPTIONS = dict(path="/auth", secure=True, httponly=True, samesite="strict")


def send_pair(response: Response, pair: auth.TokenPair) -> Token:
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(COOKIE, pair.refresh, max_age=pair.max_age, **COOKIE_OPTIONS)
    return pair.access


@router.post("/login")
def login(data: Login, db: Database, response: Response) -> Token:
    pair = auth.login(db, data)
    if not pair:
        raise unauthorized()
    return send_pair(response, pair)


@router.post("/refresh", response_model=Token)
def refresh(request: Request, db: Database, response: Response):
    """Exchange the single-use cookie for a new access token and refresh cookie."""
    credential = request.cookies.get(COOKIE)
    pair = auth.refresh(db, credential) if credential else None
    if not pair:
        error = JSONResponse({"detail": "Invalid refresh token"}, status_code=401,
                             headers={"Cache-Control": "no-store"})
        error.delete_cookie(COOKIE, **COOKIE_OPTIONS)
        return error
    return send_pair(response, pair)


@router.post("/logout", status_code=204)
def logout(request: Request, db: Database, response: Response):
    credential = request.cookies.get(COOKIE)
    if credential:
        auth.logout(db, credential)
    response.delete_cookie(COOKIE, **COOKIE_OPTIONS)


@router.get("/me")
def me(user: User, db: Database) -> Profile:
    profile = auth.profile(db, user)
    if not profile:
        raise unauthorized()
    return profile
