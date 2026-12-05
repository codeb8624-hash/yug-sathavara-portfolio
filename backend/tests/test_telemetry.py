from __future__ import annotations

from sqlalchemy import select

from app.models import Project, ProjectView


def test_view_is_counted_once_per_daily_visitor(client, db):
    first = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "summra-ai"},
    )
    second = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "summra-ai"},
    )

    assert first.status_code == 200
    assert first.json() == {
        "project_slug": "summra-ai",
        "counted": True,
        "views": 1,
    }
    assert second.status_code == 200
    assert second.json()["counted"] is False
    assert second.json()["views"] == 1

    project = db.scalar(select(Project).where(Project.slug == "summra-ai"))
    assert project.view_count == 1

    views = db.scalars(select(ProjectView)).all()
    assert len(views) == 1
    assert len(views[0].visitor_hash) == 64
    assert all(char in "0123456789abcdef" for char in views[0].visitor_hash)


def test_telemetry_unknown_project_returns_404(client):
    response = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "missing-project"},
    )

    assert response.status_code == 404


def test_telemetry_rejects_extra_fields(client):
    response = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "summra-ai", "ip": "203.0.113.10"},
    )

    assert response.status_code == 422


def test_telemetry_model_has_no_raw_network_columns():
    column_names = {column.name.lower() for column in ProjectView.__table__.columns}
    assert not any("ip" in name for name in column_names)
    assert not any("user_agent" in name for name in column_names)
    assert "visitor_hash" in column_names
