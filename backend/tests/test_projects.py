from __future__ import annotations

SUMMRA_SLUG = "summra-ai"
SVM_SLUG = "svm-school-management-system"
GCET_SLUG = "gcet-event-management-system"
HARIOM_SLUG = "hariom-machinery-erp"


def test_lists_all_seeded_projects_in_display_order(client):
    response = client.get("/api/v1/projects")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 4
    assert [project["slug"] for project in body["items"]] == [
        GCET_SLUG,
        SUMMRA_SLUG,
        SVM_SLUG,
        HARIOM_SLUG,
    ]


def test_seed_facts_are_truthful(client):
    projects = client.get("/api/v1/projects").json()["items"]
    by_slug = {project["slug"]: project for project in projects}

    assert by_slug[SUMMRA_SLUG]["repo_url"] == "https://github.com/codeb8624-hash/Summra-AI"
    assert by_slug[SUMMRA_SLUG]["visibility"] == "public"
    assert by_slug[SUMMRA_SLUG]["category"] == "ai"
    assert "ChromaDB" in by_slug[SUMMRA_SLUG]["stack"]
    assert "OpenRouter API" in by_slug[SUMMRA_SLUG]["stack"]

    assert by_slug[SVM_SLUG]["repo_url"] == (
        "https://github.com/codeb8624-hash/SVM-school-management-system"
    )
    assert by_slug[SVM_SLUG]["visibility"] == "public"
    assert by_slug[SVM_SLUG]["category"] == "erp"
    assert "Tailwind CSS" in by_slug[SVM_SLUG]["stack"]
    assert "Razorpay" not in by_slug[SVM_SLUG]["stack"]
    assert "Razorpay" not in by_slug[SVM_SLUG]["description"]

    for private_slug in (GCET_SLUG, HARIOM_SLUG):
        assert by_slug[private_slug]["visibility"] == "private"
        assert by_slug[private_slug]["repo_url"] is None
        assert by_slug[private_slug]["demo_url"] is None


def test_filters_by_category(client):
    response = client.get("/api/v1/projects", params={"category": "ai"})

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()["items"]] == [SUMMRA_SLUG]


def test_filters_by_visibility(client):
    response = client.get("/api/v1/projects", params={"visibility": "private"})

    assert response.status_code == 200
    assert {item["slug"] for item in response.json()["items"]} == {
        GCET_SLUG,
        HARIOM_SLUG,
    }


def test_filters_by_category_and_visibility_together(client):
    response = client.get(
        "/api/v1/projects",
        params={"category": "erp", "visibility": "private"},
    )

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()["items"]] == [HARIOM_SLUG]


def test_rejects_unknown_filter_values(client):
    assert client.get("/api/v1/projects", params={"category": "mobile"}).status_code == 422
    assert client.get("/api/v1/projects", params={"visibility": "draft"}).status_code == 422


def test_returns_single_project_by_slug(client):
    response = client.get(f"/api/v1/projects/{SUMMRA_SLUG}")

    assert response.status_code == 200
    assert response.json()["title"] == "Summra AI — PDF Summarizer & Q&A"
    assert response.json()["view_count"] == 0


def test_unknown_project_slug_returns_404(client):
    response = client.get("/api/v1/projects/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"
