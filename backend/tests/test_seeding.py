from __future__ import annotations

from sqlalchemy import func, select

from app.core.security import verify_password
from app.models import Project, User
from app.services.seed import seed_all


def test_startup_seeds_four_projects_and_one_admin(app, client, db):
    assert db.scalar(select(func.count()).select_from(Project)) == 4
    assert db.scalar(select(func.count()).select_from(User)) == 1

    admin = db.scalar(select(User).where(User.email == "admin@example.com"))
    assert admin is not None
    assert admin.role == "admin"
    assert admin.password_hash != "CorrectHorseBatteryStaple123!"
    assert verify_password("CorrectHorseBatteryStaple123!", admin.password_hash)


def test_seeding_is_idempotent(app, client, db):
    result = seed_all(db, app.state.settings)

    assert result.projects_created == 0
    assert result.admin_created == 0
    assert db.scalar(select(func.count()).select_from(Project)) == 4
    assert db.scalar(select(func.count()).select_from(User)) == 1


def test_seeding_does_not_overwrite_existing_projects(app, client, db):
    project = db.scalar(select(Project).where(Project.slug == "summra-ai"))
    project.title = "Admin Edited Title"
    db.commit()

    result = seed_all(db, app.state.settings)

    assert result.projects_created == 0
    refreshed = db.scalar(select(Project).where(Project.slug == "summra-ai"))
    assert refreshed.title == "Admin Edited Title"
