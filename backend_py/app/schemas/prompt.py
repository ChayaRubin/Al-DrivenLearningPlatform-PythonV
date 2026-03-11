from datetime import datetime

from pydantic import BaseModel


class PromptCategory(BaseModel):
    name: str


class PromptSubCategory(BaseModel):
    name: str


class PromptItem(BaseModel):
    id: str
    userPrompt: str
    generatedLesson: str
    categoryId: str
    subCategoryId: str
    createdAt: datetime
    category: PromptCategory | None = None
    subCategory: PromptSubCategory | None = None


class PromptHistoryResponse(BaseModel):
    data: list[PromptItem]
    total: int
    page: int
    limit: int


class PromptCreateRequest(BaseModel):
    categoryId: str
    subCategoryId: str
    prompt: str


class PromptCreateResponse(BaseModel):
    data: PromptItem

