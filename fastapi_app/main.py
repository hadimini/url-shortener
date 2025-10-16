import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import crud, models, schemas
from database import engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables
    models.Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="URL Shortener API",
    description="A modern URL shortener service with analytics",
    version="1.0.0",
    lifespan=lifespan
)


@app.post("/urls/", response_model=schemas.URLResponse)
def create_short_url(
        url: schemas.URLCreate,
        request: Request,
        db: Session = Depends(get_db)
):
    user_id = request.headers.get("X-User-ID")
    db_url = crud.create_url(db=db, url=url, user_id=user_id)
    base_url = str(request.base_url)
    return schemas.URLResponse(
        **db_url.model_dump(),
        short_url=f"{base_url}r/{db_url.short_code}"
    )


@app.get("/r/{short_code}")
def redirect_url(
        short_code: str,
        request: Request,
        db: Session = Depends(get_db)
):
    db_url = crud.get_url_by_short_code(db=db, short_code=short_code)
    if not db_url:
        raise HTTPException(status_code=404, detail="URL not found or expired")

    # Click record
    crud.create_click(
        db=db,
        url_id=db_url.id,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referrer"),
    )

    return RedirectResponse(url=db_url.original_url)


@app.get("/stats/{short_code}", response_model=schemas.URLStats)
def get_url_statistics(short_code: str, db: Session = Depends(get_db)):
    stats = crud.get_url_stats(db=db, short_code=short_code)
    if not stats:
        raise HTTPException(status_code=404, detail="URL not found")
    return stats


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "url-shortener-api"}
