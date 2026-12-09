from typing import Any, Generic, TypeVar

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.model import UserModel

ModelT = TypeVar("ModelT")


class CRUDRepository(Generic[ModelT]):
    def __init__(self, db: Session, model: type[ModelT], id_field: str):
        self.db = db
        self.model = model
        self.id_field = id_field
        self.id_column = getattr(model, id_field)

    def get_all(self) -> list[ModelT]:
        return self.db.query(self.model).all()

    def get_by_id(self, entity_id: int) -> ModelT | None:
        return (
            self.db.query(self.model)
            .filter(self.id_column == entity_id)
            .first()
        )

    def create(self, data: dict[str, Any]) -> ModelT:
        entity = self.model(**data)
        self.db.add(entity)
        self._commit()
        self.db.refresh(entity)
        return entity

    def update(self, entity: ModelT, data: dict[str, Any]) -> ModelT:
        for key, value in data.items():
            setattr(entity, key, value)
        self._commit()
        self.db.refresh(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        self.db.delete(entity)
        self._commit()

    def _commit(self) -> None:
        try:
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise


class UserRepository(CRUDRepository[UserModel]):
    def __init__(self, db: Session):
        super().__init__(db, UserModel, "user_id")

    def get_by_email(self, email: str) -> UserModel | None:
        return self.db.query(UserModel).filter(UserModel.email == email).first()

    def get_by_username_or_email(
        self,
        username: str,
        email: str,
    ) -> UserModel | None:
        return (
            self.db.query(UserModel)
            .filter((UserModel.username == username) | (UserModel.email == email))
            .first()
        )
