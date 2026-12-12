from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

import models
import security
from database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> models.User:
    """Guard 1: show me your wristband."""
    user_id = security.decode_token(token)
    user = db.get(models.User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired wristband. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_current_admin(user: models.User = Depends(get_current_user)) -> models.User:
    """Guard 2: you must also be an admin."""
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Admins only")
    return user