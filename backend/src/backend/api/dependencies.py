from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.core.database import get_session
from backend.models import Sender
from backend.schemas.auth import Profile
from backend.services.auth import authenticate

Database = Annotated[Session, Depends(get_session)]
bearer = HTTPBearer(auto_error=False)


def unauthorized():
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def current_user(db: Database, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    user = authenticate(db, credentials.credentials) if credentials else None
    if not user:
        raise unauthorized()
    return user


User = Annotated[Profile, Depends(current_user)]


def require_role(role: Sender):
    def check(user: User):
        if user.role != role:
            raise HTTPException(403, "Role not permitted")
        return user

    return check


ClientUser = Annotated[Profile, Depends(require_role(Sender.CLIENT))]
StudioUser = Annotated[Profile, Depends(require_role(Sender.STUDIO))]
