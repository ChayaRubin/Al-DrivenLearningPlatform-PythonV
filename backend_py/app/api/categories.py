from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import Category as CategoryModel
from app.models.subcategory import SubCategory as SubCategoryModel
from app.schemas.category import (
    Category as CategorySchema,
    SubCategory as SubCategorySchema,
    CategoryListResponse,
    SubCategoryListResponse,
)


router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=CategoryListResponse)
def list_categories(db: Session = Depends(get_db)) -> CategoryListResponse:
    categories = (
        db.query(CategoryModel)
        .order_by(CategoryModel.name.asc())
        .all()
    )

    items: list[CategorySchema] = []
    for c in categories:
        subs = [
            SubCategorySchema(
                id=s.id,
                name=s.name,
                categoryId=s.category_id,
                createdAt=s.created_at,
            )
            for s in c.subcategories
        ]
        items.append(
            CategorySchema(
                id=c.id,
                name=c.name,
                imageUrl=c.image_url,
                createdAt=c.created_at,
                subCategories=subs,
            )
        )
    return CategoryListResponse(data=items)


@router.get("/{category_id}/subcategories", response_model=SubCategoryListResponse)
def get_subcategories(
    category_id: str,
    db: Session = Depends(get_db),
) -> SubCategoryListResponse:
    category = db.get(CategoryModel, category_id)
    if not category:
        # Match Node: 404 via NotFoundError('Category not found')
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Category not found", "code": "NOT_FOUND"},
        )
    subs = (
        db.query(SubCategoryModel)
        .filter(SubCategoryModel.category_id == category_id)
        .order_by(SubCategoryModel.name.asc())
        .all()
    )
    data = [
        SubCategorySchema(
            id=s.id,
            name=s.name,
            categoryId=s.category_id,
            createdAt=s.created_at,
        )
        for s in subs
    ]
    return SubCategoryListResponse(data=data)

