from __future__ import annotations

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.core.database import get_db
from app.models import Article, SavedArticle, User
from app.schemas.article import ArticleListItem
from app.schemas.auth import AuthResponse, Credentials, GoogleCredential
from app.services.auth import create_token, hash_password, read_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["authentication"])


def user_payload(user: User) -> dict[str, str]:
    return {"email": user.email, "name": user.display_name}


def current_user(authorization: str | None, db: Session) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in required")
    user_id = read_token(authorization[7:].strip())
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")
    return user


@router.post("/register", response_model=AuthResponse)
def register(credentials: Credentials, db: Session = Depends(get_db)) -> AuthResponse:
    email = str(credentials.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=email, display_name=email.split("@", 1)[0], password_hash=hash_password(credentials.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return AuthResponse(token=create_token(user.id), user=user_payload(user))


@router.post("/login", response_model=AuthResponse)
def login(credentials: Credentials, db: Session = Depends(get_db)) -> AuthResponse:
    email = str(credentials.email).lower()
    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return AuthResponse(token=create_token(user.id), user=user_payload(user))


@router.post("/google", response_model=AuthResponse)
def google_login(payload: GoogleCredential, db: Session = Depends(get_db)) -> AuthResponse:
    settings = get_settings()
    if not settings.google_client_id:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured on the server")
    try:
        response = httpx.get("https://oauth2.googleapis.com/tokeninfo", params={"id_token": payload.credential}, timeout=10)
        response.raise_for_status()
        claims = response.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(status_code=401, detail="Google credential could not be verified") from None
    if claims.get("aud") != settings.google_client_id or claims.get("email_verified") != "true":
        raise HTTPException(status_code=401, detail="Google credential is not valid for this application")
    email = str(claims.get("email", "")).lower()
    google_sub = str(claims.get("sub", ""))
    if not email or not google_sub:
        raise HTTPException(status_code=401, detail="Google account information is incomplete")
    user = db.scalar(select(User).where(User.google_sub == google_sub)) or db.scalar(select(User).where(User.email == email))
    if not user:
        user = User(email=email, display_name=claims.get("name") or email.split("@", 1)[0], google_sub=google_sub)
        db.add(user)
    elif not user.google_sub:
        user.google_sub = google_sub
    db.commit()
    db.refresh(user)
    return AuthResponse(token=create_token(user.id), user=user_payload(user))


@router.get("/me")
def me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> dict[str, str]:
    return user_payload(current_user(authorization, db))


@router.get("/saved", response_model=list[ArticleListItem])
def saved(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> list[ArticleListItem]:
    user = current_user(authorization, db)
    rows = db.scalars(select(Article).join(SavedArticle).where(SavedArticle.user_id == user.id).options(joinedload(Article.category), joinedload(Article.summary)).order_by(SavedArticle.created_at.desc())).unique().all()
    from app.api.news import article_item
    return [article_item(row) for row in rows]


@router.post("/saved/{article_id}", status_code=204)
def save(article_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> None:
    user = current_user(authorization, db)
    if not db.get(Article, article_id):
        raise HTTPException(status_code=404, detail="Article not found")
    if not db.scalar(select(SavedArticle).where(SavedArticle.user_id == user.id, SavedArticle.article_id == article_id)):
        db.add(SavedArticle(user_id=user.id, article_id=article_id))
        db.commit()


@router.delete("/saved/{article_id}", status_code=204)
def unsave(article_id: int, authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> None:
    user = current_user(authorization, db)
    saved_article = db.scalar(select(SavedArticle).where(SavedArticle.user_id == user.id, SavedArticle.article_id == article_id))
    if saved_article:
        db.delete(saved_article)
        db.commit()
