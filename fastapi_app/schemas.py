from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl, Field


class URLCreate(BaseModel):
    original_url: HttpUrl
    custom_code: Optional[str] = Field(None, min_length=1, max_length=10, pattern="^[a-zA-Z0-9_-]+$")
    expires_in_days: Optional[int] = Field(None, ge=1, le=365)


class URLResponse(BaseModel):
    id: int
    short_code: str
    original_url: str
    short_url: str
    created_at: datetime
    expires_at: Optional[datetime]
    is_active: bool

    model_config = {"from_attributes": True}


class ClickResponse(BaseModel):
    id: int
    clicked_at: datetime
    ip_address: Optional[str]
    country: Optional[str]
    referrer: Optional[str]

    model_config = {"from_attributes": True}


class URLStats(BaseModel):
    short_code: str
    original_url: str
    total_clicks: int
    created_at: datetime
    clicks_today: int
    clicks_by_country: dict
