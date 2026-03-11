"""Categories API tests."""

import pytest
from fastapi.testclient import TestClient

from app.models.category import Category as CategoryModel
from app.models.subcategory import SubCategory as SubCategoryModel


def test_list_categories_empty(client: TestClient) -> None:
    response = client.get("/categories/")
    assert response.status_code == 200
    assert response.json() == {"data": []}


def test_list_categories_returns_all(client: TestClient, db_session) -> None:
    cat = CategoryModel(name="Math", image_url="/math.png")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    sub = SubCategoryModel(name="Algebra", category_id=cat.id)
    db_session.add(sub)
    db_session.commit()

    response = client.get("/categories/")
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) == 1
    assert data["data"][0]["name"] == "Math"
    assert data["data"][0]["imageUrl"] == "/math.png"
    assert len(data["data"][0]["subCategories"]) == 1
    assert data["data"][0]["subCategories"][0]["name"] == "Algebra"


def test_get_subcategories_success(client: TestClient, db_session) -> None:
    cat = CategoryModel(name="Science")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    sub1 = SubCategoryModel(name="Physics", category_id=cat.id)
    sub2 = SubCategoryModel(name="Chemistry", category_id=cat.id)
    db_session.add_all([sub1, sub2])
    db_session.commit()

    response = client.get(f"/categories/{cat.id}/subcategories")
    assert response.status_code == 200
    data = response.json()
    names = [s["name"] for s in data["data"]]
    assert "Physics" in names
    assert "Chemistry" in names


def test_get_subcategories_category_not_found(client: TestClient) -> None:
    response = client.get("/categories/nonexistent-id/subcategories")
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "Category not found"
    assert response.json()["detail"]["code"] == "NOT_FOUND"
