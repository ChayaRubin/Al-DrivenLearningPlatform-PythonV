"""Prompts API tests (AI service mocked)."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.models.category import Category as CategoryModel
from app.models.subcategory import SubCategory as SubCategoryModel


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Register a user and return Authorization header."""
    resp = client.post(
        "/auth/register",
        json={"name": "Test User", "phone": "+15550001111"},
    )
    assert resp.status_code == 201
    token = resp.json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def category_and_sub(db_session) -> tuple[str, str]:
    """Create one category and one subcategory; return (category_id, subcategory_id)."""
    cat = CategoryModel(name="Math", image_url="/math.png")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    sub = SubCategoryModel(name="Algebra", category_id=cat.id)
    db_session.add(sub)
    db_session.commit()
    db_session.refresh(sub)
    return cat.id, sub.id


@patch("app.api.prompts.ai_service.generate_lesson", new_callable=AsyncMock)
def test_create_prompt_success(
    mock_generate: AsyncMock,
    client: TestClient,
    auth_headers: dict[str, str],
    category_and_sub: tuple[str, str],
) -> None:
    mock_generate.return_value = "Mocked lesson content here."
    cat_id, sub_id = category_and_sub

    response = client.post(
        "/prompts/",
        json={
            "categoryId": cat_id,
            "subCategoryId": sub_id,
            "prompt": "Explain quadratic equations",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert "data" in data
    assert data["data"]["userPrompt"] == "Explain quadratic equations"
    assert data["data"]["generatedLesson"] == "Mocked lesson content here."
    assert data["data"]["categoryId"] == cat_id
    assert data["data"]["subCategoryId"] == sub_id
    mock_generate.assert_called_once_with(
        category_name="Math",
        subcategory_name="Algebra",
        user_prompt="Explain quadratic equations",
    )


def test_create_prompt_unauthorized_without_token(
    client: TestClient,
    category_and_sub: tuple[str, str],
) -> None:
    cat_id, sub_id = category_and_sub
    response = client.post(
        "/prompts/",
        json={
            "categoryId": cat_id,
            "subCategoryId": sub_id,
            "prompt": "Explain something",
        },
    )
    assert response.status_code == 401  # no auth header


def test_create_prompt_category_not_found(client: TestClient, auth_headers, db_session) -> None:
    cat = CategoryModel(name="Science")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    sub = SubCategoryModel(name="Physics", category_id=cat.id)
    db_session.add(sub)
    db_session.commit()
    db_session.refresh(sub)

    response = client.post(
        "/prompts/",
        json={
            "categoryId": "nonexistent-category-id",
            "subCategoryId": sub.id,
            "prompt": "Explain",
        },
        headers=auth_headers,
    )
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "Category not found"
