import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Prompt(Base):
    __tablename__ = "Prompt"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    user_prompt: Mapped[str] = mapped_column("userPrompt", String, nullable=False)
    generated_lesson: Mapped[str] = mapped_column("generatedLesson", String, nullable=False)
    user_id: Mapped[str] = mapped_column(
        "userId", String, ForeignKey("User.id"), nullable=False, index=True
    )
    category_id: Mapped[str] = mapped_column(
        "categoryId", String, ForeignKey("Category.id"), nullable=False
    )
    subcategory_id: Mapped[str] = mapped_column(
        "subCategoryId", String, ForeignKey("SubCategory.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        "createdAt", DateTime, nullable=False, index=True, default=_utc_now
    )

    user: Mapped["User"] = relationship("User", back_populates="prompts")
    category: Mapped["Category"] = relationship("Category", back_populates="prompts")
    subcategory: Mapped["SubCategory"] = relationship(
        "SubCategory", back_populates="prompts"
    )

