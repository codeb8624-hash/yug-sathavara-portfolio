"""Idempotent portfolio project and admin bootstrap seeding."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import hash_password
from app.models import Project, User
from app.repositories import ProjectRepository, UserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SeedResult:
    projects_created: int
    admin_created: int


SEED_PROJECTS: tuple[dict[str, object], ...] = (
    {
        "slug": "gcet-event-management-system",
        "title": "GCET Event Management System",
        "summary": (
            "Private academic case study centralizing event proposals, student "
            "registrations, approvals, scheduling, and attendance verification."
        ),
        "description": (
            "Coordinating college-wide technical and cultural events across multiple "
            "departments at GCET required a single reliable portal for event proposals, "
            "student registrations, approvals, and attendance verification.\n\n"
            "Built structured role-based dashboards for Student participants, Event "
            "Coordinators, and Administrative approvers; implemented conflict-free event "
            "scheduling, registration capacity validation, and participant status tracking; "
            "and designed normalized MySQL tables to preserve approval and participation "
            "history."
        ),
        "category": "web",
        "visibility": "private",
        "stack": [
            "PHP",
            "MySQL",
            "JavaScript",
            "HTML5/CSS3",
            "Role-Based Access Control",
        ],
        "repo_url": None,
        "demo_url": None,
        "featured": False,
        "display_order": 1,
    },
    {
        "slug": "summra-ai",
        "title": "Summra AI — PDF Summarizer & Q&A",
        "summary": (
            "Kotlin Android client backed by a Python/FastAPI RAG service using "
            "ChromaDB vector search and OpenRouter-hosted language models."
        ),
        "description": (
            "Extracting usable, context-grounded insights from dense multi-page PDF "
            "documents requires semantic retrieval rather than naive prompt stuffing.\n\n"
            "Built a native Kotlin Android client with Jetpack Compose, Room persistence, "
            "and Material 3 theming; engineered an asynchronous Python/FastAPI backend "
            "that parses PDFs into semantic chunks and indexes embeddings in ChromaDB; "
            "and integrated OpenRouter LLM routing to synthesize summaries and answer "
            "questions from retrieved document context."
        ),
        "category": "ai",
        "visibility": "public",
        "stack": [
            "Kotlin",
            "Jetpack Compose",
            "Room",
            "FastAPI",
            "ChromaDB",
            "OpenRouter API",
            "RAG",
        ],
        "repo_url": "https://github.com/codeb8624-hash/Summra-AI",
        "demo_url": None,
        "featured": True,
        "display_order": 2,
    },
    {
        "slug": "svm-school-management-system",
        "title": "SVM School Management System",
        "summary": (
            "PHP/MySQL school ERP with role-based Admin, Teacher, Student, and Parent "
            "workflows for attendance, results, materials, notices, and fees."
        ),
        "description": (
            "Schools relying on disconnected spreadsheets and paper registers face "
            "delays in daily attendance, student record retrieval, and fee "
            "reconciliation.\n\n"
            "Built role-based dashboards for Admin, Teacher, Student, and Parent "
            "accounts; implemented PHP/MySQL and AJAX workflows for attendance, results, "
            "study materials, notices, and fee management; and integrated Razorpay "
            "payment references into the fee module for online transaction tracking."
        ),
        "category": "erp",
        "visibility": "public",
        "stack": ["PHP", "MySQL", "AJAX", "JavaScript", "Razorpay"],
        "repo_url": "https://github.com/codeb8624-hash/SVM-school-management-system",
        "demo_url": None,
        "featured": True,
        "display_order": 3,
    },
    {
        "slug": "hariom-machinery-erp",
        "title": "Hariom Machinery ERP",
        "summary": (
            "Private client ERP case study covering machinery inventory, stock movement, "
            "orders, billing, and day-to-day operational reporting."
        ),
        "description": (
            "Industrial machinery businesses need real-time visibility into spare parts "
            "and equipment inventory, customer orders, and invoicing to reduce manual "
            "ledger errors.\n\n"
            "Digitized machinery inventory tracking, stock inward/outward logs, and "
            "supplier/client records; built billing and order lifecycle modules for "
            "quotation-to-invoice generation; and focused on fast data-entry ergonomics "
            "and clear tabular reporting for operational staff."
        ),
        "category": "erp",
        "visibility": "private",
        "stack": [
            "Full-Stack Web",
            "Relational SQL",
            "Inventory Management",
            "Billing & ERP Logic",
        ],
        "repo_url": None,
        "demo_url": None,
        "featured": False,
        "display_order": 4,
    },
)


def seed_all(session: Session, settings: Settings) -> SeedResult:
    """Insert missing seed rows and commit. Existing rows are never overwritten."""
    project_repo = ProjectRepository(session)
    user_repo = UserRepository(session)

    projects_created = 0
    for payload in SEED_PROJECTS:
        slug = str(payload["slug"])
        if project_repo.get_by_slug(slug) is None:
            project_repo.add(Project(**payload))
            projects_created += 1

    admin_created = 0
    if settings.admin_email is not None and settings.admin_password is not None:
        email = str(settings.admin_email).strip().lower()
        existing = user_repo.get_by_email(email)
        if existing is None:
            user_repo.add(
                User(
                    email=email,
                    password_hash=hash_password(
                        settings.admin_password.get_secret_value(),
                        settings.password_hash_iterations,
                    ),
                    role="admin",
                    is_active=True,
                )
            )
            admin_created = 1
        elif existing.role != "admin":
            raise RuntimeError(
                "Configured ADMIN_EMAIL belongs to a non-admin account; refusing to elevate it"
            )

    session.commit()
    logger.info(
        "Seed complete: projects_created=%s admin_created=%s",
        projects_created,
        admin_created,
    )
    return SeedResult(projects_created=projects_created, admin_created=admin_created)
