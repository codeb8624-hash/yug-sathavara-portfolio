"""Persistence helpers. All access is parameterized SQLAlchemy ORM/2.0 Core."""

from __future__ import annotations

from datetime import date

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models import AuditLog, Inquiry, Project, ProjectView, User
from app.schemas import ProjectCategory, ProjectVisibility


class ProjectRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(
        self,
        *,
        category: ProjectCategory | None = None,
        visibility: ProjectVisibility | None = None,
    ) -> list[Project]:
        statement = select(Project)
        if category is not None:
            statement = statement.where(Project.category == category.value)
        if visibility is not None:
            statement = statement.where(Project.visibility == visibility.value)
        statement = statement.order_by(Project.display_order, Project.id)
        return list(self.session.scalars(statement).all())

    def count(self) -> int:
        return int(self.session.scalar(select(func.count()).select_from(Project)) or 0)

    def get_by_id(self, project_id: int) -> Project | None:
        return self.session.get(Project, project_id)

    def get_by_slug(self, slug: str) -> Project | None:
        return self.session.scalar(select(Project).where(Project.slug == slug))

    def add(self, project: Project) -> Project:
        self.session.add(project)
        self.session.flush()
        self.session.refresh(project)
        return project

    def delete(self, project: Project) -> None:
        self.session.delete(project)
        self.session.flush()

    def increment_views(self, project_id: int) -> None:
        self.session.execute(
            update(Project)
            .where(Project.id == project_id)
            .values(view_count=Project.view_count + 1)
        )


class InquiryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, inquiry: Inquiry) -> Inquiry:
        self.session.add(inquiry)
        self.session.flush()
        self.session.refresh(inquiry)
        return inquiry

    def list(self, *, limit: int, offset: int) -> list[Inquiry]:
        statement = (
            select(Inquiry)
            .order_by(Inquiry.created_at.desc(), Inquiry.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.scalars(statement).all())

    def count(self) -> int:
        return int(self.session.scalar(select(func.count()).select_from(Inquiry)) or 0)


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        return self.session.scalar(select(User).where(User.email == normalized))

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        self.session.refresh(user)
        return user


class AuditRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, entry: AuditLog) -> AuditLog:
        self.session.add(entry)
        self.session.flush()
        return entry

    def list_recent(self, *, limit: int = 100) -> list[AuditLog]:
        statement = select(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit)
        return list(self.session.scalars(statement).all())


class ViewRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, project_id: int, visitor_hash: str, viewed_on: date) -> ProjectView | None:
        return self.session.scalar(
            select(ProjectView).where(
                ProjectView.project_id == project_id,
                ProjectView.visitor_hash == visitor_hash,
                ProjectView.viewed_on == viewed_on,
            )
        )

    def add(self, view: ProjectView) -> ProjectView:
        self.session.add(view)
        self.session.flush()
        return view
