"""Pydantic v2 request and response schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    StringConstraints,
    field_validator,
    model_validator,
)

Slug = Annotated[
    str,
    StringConstraints(
        min_length=2,
        max_length=120,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    ),
]
StackItem = Annotated[str, StringConstraints(min_length=1, max_length=40)]


class ProjectCategory(str, Enum):
    AI = "ai"
    ERP = "erp"
    WEB = "web"


class ProjectVisibility(str, Enum):
    PUBLIC = "public"
    PRIVATE = "private"


class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: Slug | None = None
    title: str = Field(min_length=2, max_length=160)
    summary: str = Field(min_length=10, max_length=600)
    description: str = Field(default="", max_length=5000)
    category: ProjectCategory
    visibility: ProjectVisibility = ProjectVisibility.PUBLIC
    stack: list[StackItem] = Field(default_factory=list, max_length=20)
    repo_url: HttpUrl | None = None
    demo_url: HttpUrl | None = None
    featured: bool = False
    display_order: int = Field(default=0, ge=0, le=10_000)

    @field_validator("stack")
    @classmethod
    def validate_stack(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("Stack entries must be unique")
        return value


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    slug: Slug | None = None
    title: str | None = Field(default=None, min_length=2, max_length=160)
    summary: str | None = Field(default=None, min_length=10, max_length=600)
    description: str | None = Field(default=None, max_length=5000)
    category: ProjectCategory | None = None
    visibility: ProjectVisibility | None = None
    stack: list[StackItem] | None = Field(default=None, max_length=20)
    repo_url: HttpUrl | None = None
    demo_url: HttpUrl | None = None
    featured: bool | None = None
    display_order: int | None = Field(default=None, ge=0, le=10_000)

    @field_validator("stack")
    @classmethod
    def validate_stack(cls, value: list[str] | None) -> list[str] | None:
        if value is not None and len(set(value)) != len(value):
            raise ValueError("Stack entries must be unique")
        return value

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "ProjectUpdate":
        non_nullable = {
            "slug",
            "title",
            "summary",
            "description",
            "category",
            "visibility",
            "stack",
            "featured",
            "display_order",
        }
        for field_name in non_nullable & self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    summary: str
    description: str
    category: ProjectCategory
    visibility: ProjectVisibility
    stack: list[str]
    repo_url: str | None
    demo_url: str | None
    featured: bool
    display_order: int
    view_count: int
    created_at: datetime
    updated_at: datetime


class ProjectListResponse(BaseModel):
    items: list[ProjectRead]
    total: int


class InquiryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    company: str | None = Field(default=None, max_length=120)
    project_slug: Slug | None = None
    message: str = Field(min_length=10, max_length=5000)

    @field_validator("name", "company")
    @classmethod
    def reject_control_characters(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if any(ord(char) < 32 for char in value):
            raise ValueError("Control characters are not permitted")
        return value

    @field_validator("message")
    @classmethod
    def reject_nul_and_controls(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("NUL characters are not permitted")
        allowed = {"\n", "\r", "\t"}
        if any(ord(char) < 32 and char not in allowed for char in value):
            raise ValueError("Unsupported control characters")
        return value


class InquiryReceipt(BaseModel):
    id: int
    status: Literal["received"] = "received"
    created_at: datetime


class InquiryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    company: str | None
    message: str
    project_id: int | None
    status: str
    created_at: datetime


class InquiryListResponse(BaseModel):
    items: list[InquiryRead]
    total: int


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserSummary


class ViewEventCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    project_slug: Slug


class ViewEventResponse(BaseModel):
    project_slug: str
    counted: bool
    views: int


class HealthResponse(BaseModel):
    status: Literal["ok"]
    database: Literal["ok"]
    version: str
    environment: str
