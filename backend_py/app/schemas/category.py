from datetime import datetime

from pydantic import BaseModel


class SubCategory(BaseModel):
    id: str
    name: str
    categoryId: str
    createdAt: datetime


class Category(BaseModel):
    id: str
    name: str
    imageUrl: str | None = None
    createdAt: datetime
    subCategories: list[SubCategory] = []


class CategoryListResponse(BaseModel):
    data: list[Category]


class SubCategoryListResponse(BaseModel):
    data: list[SubCategory]

