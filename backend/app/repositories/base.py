from typing import Generic, Type, TypeVar

from sqlalchemy.orm import Session

from app.db.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic repository providing basic CRUD operations.

    Subclasses must set `model` to the SQLAlchemy model class.
    This keeps data access logic in one place, separate from
    business logic (services) and HTTP handling (routes).
    """

    model: Type[ModelType]

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, id: str) -> ModelType | None:
        return (
            self.db.query(self.model)
            .filter(self.model.id == id)
            .first()
        )

    def list(self, skip: int = 0, limit: int = 100) -> list[ModelType]:
        return (
            self.db.query(self.model)
            .order_by(self.model.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, id: str) -> bool:
        obj = self.get_by_id(id)
        if obj is None:
            return False
        self.db.delete(obj)
        self.db.commit()
        return True
