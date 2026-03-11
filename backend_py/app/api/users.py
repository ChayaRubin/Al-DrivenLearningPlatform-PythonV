from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.prompt import Prompt
from app.models.user import User
from app.schemas.auth import UserPublic
from app.schemas.prompt import PromptItem, PromptHistoryResponse, PromptCategory, PromptSubCategory


router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def get_me(current_user: Annotated[User, Depends(get_current_user)]) -> dict:
    user_public = UserPublic(
        id=current_user.id,
        name=current_user.name,
        phone=current_user.phone,
        role=current_user.role,
        createdAt=current_user.created_at,
    )
    return {"data": user_public}


@router.get("/me/history", response_model=PromptHistoryResponse)
def get_my_history(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
) -> PromptHistoryResponse:
    page = max(1, page)
    limit = min(50, max(1, limit))
    skip = (page - 1) * limit
    query = (
        db.query(Prompt)
        .filter(Prompt.user_id == current_user.id)
        .order_by(Prompt.created_at.desc())
    )
    total = query.count()
    prompts = query.offset(skip).limit(limit).all()

    items: list[PromptItem] = []
    for p in prompts:
        items.append(
            PromptItem(
                id=p.id,
                userPrompt=p.user_prompt,
                generatedLesson=p.generated_lesson,
                categoryId=p.category_id,
                subCategoryId=p.subcategory_id,
                createdAt=p.created_at,
                category=PromptCategory(name=p.category.name) if p.category else None,
                subCategory=PromptSubCategory(name=p.subcategory.name)
                if p.subcategory
                else None,
            )
        )

    return PromptHistoryResponse(data=items, total=total, page=page, limit=limit)

