from __future__ import annotations

from sqlalchemy import func, select

from app.models import AuditLog, Project, ProjectView


def create_payload(**overrides):
    payload = {
        "title": "Portfolio API",
        "summary": "A hardened backend for project data, inquiries, and telemetry.",
        "description": "Admin-created project used by the CRUD regression tests.",
        "category": "web",
        "visibility": "public",
        "stack": ["FastAPI", "SQLAlchemy", "SQLite"],
        "repo_url": "https://github.com/example/portfolio-api",
        "display_order": 9,
    }
    payload.update(overrides)
    return payload


def test_admin_can_create_update_and_delete_project(client, admin_headers, db):
    created = client.post(
        "/api/v1/projects",
        headers=admin_headers,
        json=create_payload(),
    )

    assert created.status_code == 201, created.text
    project = created.json()
    assert project["slug"] == "portfolio-api"
    assert project["repo_url"] == "https://github.com/example/portfolio-api"
    project_id = project["id"]

    updated = client.patch(
        f"/api/v1/projects/{project_id}",
        headers=admin_headers,
        json={"summary": "Updated summary for the administrator CRUD test."},
    )

    assert updated.status_code == 200
    assert updated.json()["summary"].startswith("Updated summary")

    deleted = client.delete(f"/api/v1/projects/{project_id}", headers=admin_headers)
    assert deleted.status_code == 204

    missing = client.get("/api/v1/projects/portfolio-api")
    assert missing.status_code == 404

    db.expire_all()
    assert db.get(Project, project_id) is None

    actions = set(
        db.scalars(
            select(AuditLog.action).where(
                AuditLog.action.in_(
                    ["project.create", "project.update", "project.delete"]
                )
            )
        ).all()
    )
    assert actions == {"project.create", "project.update", "project.delete"}


def test_admin_crud_audit_entries_have_no_secrets(client, admin_headers, db):
    created = client.post(
        "/api/v1/projects",
        headers=admin_headers,
        json=create_payload(title="Audited Project", slug="audited-project"),
    )
    assert created.status_code == 201
    project_id = created.json()["id"]
    client.patch(
        f"/api/v1/projects/{project_id}",
        headers=admin_headers,
        json={"summary": "Audited update summary with enough characters."},
    )
    client.delete(f"/api/v1/projects/{project_id}", headers=admin_headers)

    entries = db.scalars(
        select(AuditLog).where(AuditLog.action.like("project.%"))
    ).all()
    assert len(entries) == 3
    for entry in entries:
        serialized = str(entry.details).lower()
        assert "password" not in serialized
        assert "token" not in serialized
        assert "127.0.0.1" not in serialized
        assert "testclient" not in serialized
        assert entry.request_id


def test_duplicate_slug_returns_409(client, admin_headers):
    first = client.post(
        "/api/v1/projects",
        headers=admin_headers,
        json=create_payload(title="Duplicate Project", slug="duplicate-project"),
    )
    assert first.status_code == 201

    second = client.post(
        "/api/v1/projects",
        headers=admin_headers,
        json=create_payload(title="Duplicate Project Two", slug="duplicate-project"),
    )

    assert second.status_code == 409


def test_unknown_project_update_and_delete_return_404(client, admin_headers):
    update = client.patch(
        "/api/v1/projects/99999",
        headers=admin_headers,
        json={"summary": "No such project exists for this update."},
    )
    delete = client.delete("/api/v1/projects/99999", headers=admin_headers)

    assert update.status_code == 404
    assert delete.status_code == 404


def test_project_mass_assignment_is_rejected(client, admin_headers):
    for extra in ({"is_admin": True}, {"role": "admin"}, {"view_count": 99999}):
        response = client.post(
            "/api/v1/projects",
            headers=admin_headers,
            json=create_payload(**extra),
        )
        assert response.status_code == 422


def test_project_update_rejects_null_required_fields(client, admin_headers, db):
    project = db.scalar(select(Project).where(Project.slug == "summra-ai"))
    response = client.patch(
        f"/api/v1/projects/{project.id}",
        headers=admin_headers,
        json={"title": None},
    )

    assert response.status_code == 422


def test_delete_cascades_project_views(client, admin_headers, db):
    project = db.scalar(select(Project).where(Project.slug == "summra-ai"))
    project_id = project.id

    viewed = client.post(
        "/api/v1/telemetry/view",
        json={"project_slug": "summra-ai"},
    )
    assert viewed.status_code == 200

    deleted = client.delete(f"/api/v1/projects/{project_id}", headers=admin_headers)
    assert deleted.status_code == 204

    db.expire_all()
    assert db.get(Project, project_id) is None
    assert db.scalar(select(func.count()).select_from(ProjectView)) == 0
