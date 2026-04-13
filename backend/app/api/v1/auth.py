from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Form, Request
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from typing import Any, Optional, Annotated

from app.api.deps import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin
from app.schemas.token import Token

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(user_in: UserCreate, db: Session = Depends(get_db)) -> Any:
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login", response_model=Token)
async def login(
    request: Request,
    db: Session = Depends(get_db),
    username: Annotated[Optional[str], Form()] = None,
    password: Annotated[Optional[str], Form()] = None
) -> Any:
    """
    Login using either OAuth2 form format or JSON body format.
    - OAuth2 form: username (email) and password fields
    - JSON body: email and password fields
    """
    email = None
    pwd = None
    
    if username and password:
        email = username
        pwd = password
    else:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            try:
                body = await request.json()
                email = body.get("email")
                pwd = body.get("password")
            except Exception:
                pass
    
    if not email or not pwd:
        raise HTTPException(
            status_code=400,
            detail="Please provide login credentials"
        )
    
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(pwd, user.hashed_password):
        raise HTTPException(
            status_code=400, detail="Incorrect email or password"
        )
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}