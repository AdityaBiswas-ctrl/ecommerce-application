from typing import Any, Generic, TypeVar

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.logging_config import get_logger
from app.model import AddressModel, ItemModel, OrderModel, UserModel
from app.repositories import CRUDRepository, UserRepository
from app.security import create_access_token, hash_password, verify_password

ModelT = TypeVar("ModelT")
logger = get_logger(__name__)


class CRUDService(Generic[ModelT]):
    def __init__(
        self,
        repository: CRUDRepository[ModelT],
        entity_name: str,
    ):
        self.repository = repository
        self.entity_name = entity_name

    def list(self) -> list[ModelT]:
        return self.repository.get_all()

    def get(self, entity_id: int) -> ModelT:
        entity = self.repository.get_by_id(entity_id)
        if entity is None:
            raise HTTPException(
                status_code=404,
                detail=f"{self.entity_name} not found",
            )
        return entity

    def create(self, data: dict[str, Any]) -> ModelT:
        entity = self.repository.create(data)
        logger.info(
            "Created %s id=%s",
            self.entity_name,
            getattr(entity, self.repository.id_field),
        )
        return entity

    def update(self, entity_id: int, data: dict[str, Any]) -> ModelT:
        entity = self.get(entity_id)
        updated = self.repository.update(entity, data)
        logger.info("Updated %s id=%s", self.entity_name, entity_id)
        return updated

    def delete(self, entity_id: int) -> None:
        entity = self.get(entity_id)
        self.repository.delete(entity)
        logger.info("Deleted %s id=%s", self.entity_name, entity_id)


class UserService(CRUDService[UserModel]):
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)
        super().__init__(self.user_repository, "User")

    def register(self, data: dict[str, Any]) -> UserModel:
        password = data.get("password")
        if not password:
            raise HTTPException(status_code=400, detail="Password is required")
        if self.user_repository.get_by_username_or_email(
            data["username"],
            data["email"],
        ):
            raise HTTPException(
                status_code=409,
                detail="Username or email already exists",
            )

        user = self.user_repository.create(
            {
                "username": data["username"],
                "email": data["email"],
                "age": data.get("age"),
                "hashed_password": hash_password(password),
            }
        )
        logger.info("Registered user id=%s", user.user_id)
        return user

    def create_user(self, data: dict[str, Any]) -> UserModel:
        user_data = {key: value for key, value in data.items() if key != "password"}
        password = data.get("password")
        if password:
            user_data["hashed_password"] = hash_password(password)
        return self.create(user_data)

    def update_user(self, user_id: int, data: dict[str, Any]) -> UserModel:
        user_data = {key: value for key, value in data.items() if key != "password"}
        password = data.get("password")
        if password:
            user_data["hashed_password"] = hash_password(password)
        return self.update(user_id, user_data)


class AuthService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)

    def login(self, email: str, password: str) -> str:
        user = self.user_repository.get_by_email(email)
        if (
            not user
            or not user.hashed_password
            or not verify_password(password, user.hashed_password)
        ):
            logger.warning("Failed login attempt")
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        logger.info("User logged in id=%s", user.user_id)
        return create_access_token(user.email)


class OrderService(CRUDService[OrderModel]):
    def __init__(self, db: Session):
        super().__init__(CRUDRepository(db, OrderModel, "order_id"), "Order")


class ItemService(CRUDService[ItemModel]):
    def __init__(self, db: Session):
        super().__init__(CRUDRepository(db, ItemModel, "item_id"), "Item")


class AddressService(CRUDService[AddressModel]):
    def __init__(self, db: Session):
        super().__init__(CRUDRepository(db, AddressModel, "address_id"), "Address")
