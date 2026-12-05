from __future__ import annotations

import pytest
from sqlalchemy import select

from app.models import Inquiry

VALID_INQUIRY = {
    "name": "Asha Patel",
    "email": "Asha@Example.com",
    "company": "Example Labs",
    "project_slug": "summra-ai",
    "message": "I would like to request a walkthrough of the Summra AI architecture.",
}


def test_accepts_valid_inquiry_without_echoing_pii(client, db):
    response = client.post("/api/v1/inquiries", json=VALID_INQUIRY)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "received"
    assert body["id"] > 0
    assert "email" not in body
    assert "message" not in body

    inquiry = db.scalar(select(Inquiry).where(Inquiry.id == body["id"]))
    assert inquiry is not None
    assert inquiry.email == "asha@example.com"
    assert inquiry.project_id is not None


def test_accepts_inquiry_without_project(client):
    payload = dict(VALID_INQUIRY)
    payload.pop("project_slug")

    response = client.post("/api/v1/inquiries", json=payload)

    assert response.status_code == 201


def test_unknown_project_returns_404(client):
    payload = dict(VALID_INQUIRY, project_slug="missing-project")

    response = client.post("/api/v1/inquiries", json=payload)

    assert response.status_code == 404


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"message": "too short"},
        {"name": "A"},
        {"project_slug": "Not A Slug"},
    ],
)
def test_rejects_invalid_inquiry_fields(client, overrides):
    payload = {**VALID_INQUIRY, **overrides}

    response = client.post("/api/v1/inquiries", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize("extra_field", ["is_admin", "role", "status", "id"])
def test_rejects_mass_assignment_fields(client, extra_field):
    payload = {**VALID_INQUIRY, extra_field: "admin"}

    response = client.post("/api/v1/inquiries", json=payload)

    assert response.status_code == 422


def test_requires_admin_to_read_inquiries(client):
    response = client.get("/api/v1/inquiries")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_admin_can_read_inquiries(client, admin_headers):
    created = client.post("/api/v1/inquiries", json=VALID_INQUIRY)
    assert created.status_code == 201

    response = client.get("/api/v1/inquiries", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["email"] == "asha@example.com"
    assert body["items"][0]["message"] == VALID_INQUIRY["message"]
