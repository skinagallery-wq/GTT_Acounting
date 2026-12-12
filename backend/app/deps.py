import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .db import get_db
from .models import User
from .security import read_token

oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")

def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> User:
    try:
        claims = read_token(token)
        uid, cid = int(claims["sub"]), int(claims["company_id"])
    except (jwt.PyJWTError, KeyError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid or expired access token")
    user = db.query(User).filter(User.id == uid, User.company_id == cid, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User is not active")
    return user
