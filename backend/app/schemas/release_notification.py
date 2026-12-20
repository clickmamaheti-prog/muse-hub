"""Schemas for release update notifications."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ReleaseNotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    release_key: str
    kind: Literal["server", "apk"]
    title: str
    body: str
    apk_url: str | None = None
    apk_version: str | None = None
    published_at: datetime


class ReleaseNotificationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    release_key: str | None = Field(default=None, min_length=3, max_length=120)
    kind: Literal["server", "apk"] = "server"
    title: str = Field(min_length=3, max_length=160)
    body: str = Field(min_length=3, max_length=2000)
    apk_url: str | None = Field(default=None, max_length=1024)
    apk_version: str | None = Field(default=None, max_length=40)

    @field_validator("title", "body")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def _apk_fields(self):
        if self.kind == "apk":
            if not self.apk_url or not self.apk_url.startswith("https://"):
                raise ValueError("Tautan download APK wajib HTTPS")
        else:
            self.apk_url = None
            self.apk_version = None
        return self


class ReleaseNotificationReadOut(BaseModel):
    notification_id: int
    read: bool = True
