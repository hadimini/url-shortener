import random
import string
from datetime import datetime, timedelta

from sqlalchemy import func, Date, or_
from sqlalchemy.orm import Session

import models
import schemas


def generate_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


# def create_url(db: Session, url: schemas.URLCreate, user_id: str = None) -> models.URL:
#     short_code = url.custom_code or generate_short_code()
#     expires_at = None
#
#     if url.expires_in_days:
#         expires_at = datetime.now() + timedelta(days=url.expires_in_days)
#
#     db_url = models.URL(
#         original_url=url.original_url,
#         short_code=short_code,
#         expires_at=expires_at,
#         user_id=user_id,
#     )
#
#     db.add(db_url)
#     db.commit()
#     db.refresh(db_url)
#     return db_url

def create_url(db: Session, url: schemas.URLCreate, user_id: str = None) -> models.URL:
    # Convert Pydantic Url to string
    original_url_str = str(url.original_url)

    short_code = url.custom_code or generate_short_code()

    expires_at = None
    if url.expires_in_days:
        expires_at = datetime.now() + timedelta(days=url.expires_in_days)

    db_url = models.URL(
        original_url=original_url_str,  # Use string instead of Url object
        short_code=short_code,
        expires_at=expires_at,
        user_id=user_id
    )

    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    print(db_url.id)
    return db_url


def get_url_by_short_code(db: Session, short_code: str) -> models.URL:
    q = db.query(models.URL).filter(
        models.URL.short_code == short_code,
        models.URL.is_active == True,
        or_(
            models.URL.expires_at > datetime.now(),  # Not expired
            models.URL.expires_at.is_(None)  # OR never expires
        )
    )
    return q.first()


def create_click(db: Session, url_id: int, ip_address: str = None, user_agent: str = None, referrer: str = None) -> models.Click:
    db_click = models.Click(
        url_id=url_id,
        ip_address=ip_address,
        user_agent=user_agent,
        referrer=referrer,
    )
    db.add(db_click)
    db.commit()
    db.refresh(db_click)
    return db_click


def get_url_stats(db: Session, short_code: str) -> schemas.URLStats:
    url = db.query(models.URL).filter(models.URL.short_code ==  short_code).first()

    if not url:
        return None

    total_clicks = db.query(models.Click).filter(models.Click.url_id == url.id).count()
    today = datetime.now().date()
    clicks_today = db.query(models.Click).filter(
        models.Click.url_id == url.id,
        func.date(models.Click.clicked_at) == today
    ).count()

    clicks_by_country = db.query(
        models.Click.country,
        func.count(models.Click.id)
    ).filter(
        models.Click.url_id == url.id
    ).group_by(models.Click.country).all()

    return schemas.URLStats(
        short_code=url.short_code,
        original_url=url.original_url,
        total_clicks=total_clicks,
        created_at=url.created_at,
        clicks_today=clicks_today,
        clicks_by_country=dict(clicks_by_country),
    )