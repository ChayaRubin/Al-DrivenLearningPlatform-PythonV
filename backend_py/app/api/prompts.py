from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.category import Category
from app.models.prompt import Prompt
from app.models.subcategory import SubCategory
from app.models.user import User
from app.schemas.prompt import (
    PromptCreateRequest,
    PromptCreateResponse,
    PromptItem,
    PromptCategory,
    PromptSubCategory,
)
from app.services import ai_service


router = APIRouter(prefix="/prompts", tags=["prompts"])


@router.post("/", response_model=PromptCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_prompt(
    payload: PromptCreateRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db),
) -> PromptCreateResponse:
    category = db.get(Category, payload.categoryId)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "Category not found", "code": "NOT_FOUND"},
        )
    subcategory = db.get(SubCategory, payload.subCategoryId)
    if not subcategory or subcategory.category_id != category.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "SubCategory not found", "code": "NOT_FOUND"},
        )

    try:
        generated_lesson = await ai_service.generate_lesson(
            category_name=category.name,
            subcategory_name=subcategory.name,
            user_prompt=payload.prompt,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": f"AI service error: {exc}", "code": "AI_ERROR"},
        ) from exc

    prompt = Prompt(
        user_id=current_user.id,
        category_id=category.id,
        subcategory_id=subcategory.id,
        user_prompt=payload.prompt,
        generated_lesson=generated_lesson,
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)

    item = PromptItem(
        id=prompt.id,
        userPrompt=prompt.user_prompt,
        generatedLesson=prompt.generated_lesson,
        categoryId=prompt.category_id,
        subCategoryId=prompt.subcategory_id,
        createdAt=prompt.created_at,
        category=PromptCategory(name=category.name),
        subCategory=PromptSubCategory(name=subcategory.name),
    )
    return PromptCreateResponse(data=item)

