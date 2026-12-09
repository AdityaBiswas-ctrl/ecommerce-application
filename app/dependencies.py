from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import (
    AddressService,
    AuthService,
    ItemService,
    OrderService,
    UserService,
)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db)


def get_item_service(db: Session = Depends(get_db)) -> ItemService:
    return ItemService(db)


def get_address_service(db: Session = Depends(get_db)) -> AddressService:
    return AddressService(db)
