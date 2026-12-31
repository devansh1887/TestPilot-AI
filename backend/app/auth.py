import os
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from app.database import Session, User

load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]
router = APIRouter(prefix="/auth")


class Credentials(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=64)


@router.post("/signup")
def signup(data: Credentials):
    email = data.email.strip().lower()
    with Session() as db:
        if db.query(User).filter_by(email=email).first():
            raise HTTPException(400, "Email already registered")
        hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
        db.add(User(email=email, password_hash=hashed))
        db.commit()
    return {"message": "Account created"}


@router.post("/login")
def login(data: Credentials):
    with Session() as db:
        user = db.query(User).filter_by(email=data.email.strip().lower()).first()
    if not user or not bcrypt.checkpw(data.password.encode(), user.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")
    expiry = datetime.now(timezone.utc) + timedelta(hours=2)
    token = jwt.encode({"sub": str(user.id), "exp": expiry}, SECRET_KEY, algorithm="HS256")
    return {"access_token": token}


def current_user_id(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        data = jwt.decode(cred.credentials, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    return int(data["sub"])


@router.get("/me")
def me(user_id: int = Depends(current_user_id)):
    return {"user_id": user_id}