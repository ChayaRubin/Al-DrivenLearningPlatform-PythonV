import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SubCategory(Base):
    __tablename__ = "SubCategory"

    id: Mapped[str] = mapped_column(
        String, primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    category_id: Mapped[str] = mapped_column(
        "categoryId", String, ForeignKey("Category.id"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        "createdAt", DateTime, nullable=False, default=_utc_now
    )

    category: Mapped["Category"] = relationship("Category", back_populates="subcategories")
    prompts: Mapped[list["Prompt"]] = relationship("Prompt", back_populates="subcategory")

