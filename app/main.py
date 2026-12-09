from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import Depends, FastAPI, Request
from fastapi.security import OAuth2PasswordRequestForm

from app.database import database
from app.dependencies import (
    get_address_service,
    get_auth_service,
    get_item_service,
    get_order_service,
    get_user_service,
)
from app.logging_config import configure_logging, get_logger
from app.model import UserModel
from app.schemas import (
    AddressCreate,
    AddressResponse,
    ItemCreate,
    ItemResponse,
    OrderCreate,
    OrderResponse,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from app.security import get_current_user
from app.services import (
    AddressService,
    AuthService,
    ItemService,
    OrderService,
    UserService,
)

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.create_tables()
    logger.info("API started")
    yield
    logger.info("API stopped")


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    started_at = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Request failed method=%s path=%s",
            request.method,
            request.url.path,
        )
        raise

    duration_ms = (perf_counter() - started_at) * 1000
    logger.info(
        "Request completed method=%s path=%s status_code=%s duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.post("/auth/register", response_model=UserResponse)
def register_user(
    user: UserCreate,
    service: UserService = Depends(get_user_service),
):
    return service.register(user.model_dump())


@app.post("/auth/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    return TokenResponse(
        access_token=service.login(form_data.username, form_data.password)
    )


@app.get("/auth/me", response_model=UserResponse)
def get_me(current_user: UserModel = Depends(get_current_user)):
    return current_user


@app.post("/users", response_model=UserResponse)
def create_user(
    user: UserCreate,
    service: UserService = Depends(get_user_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.create_user(user.model_dump())


@app.post("/orders", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    service: OrderService = Depends(get_order_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.create(order.model_dump())


@app.post("/items", response_model=ItemResponse)
def create_item(
    item: ItemCreate,
    service: ItemService = Depends(get_item_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.create(item.model_dump())


@app.post("/addresses", response_model=AddressResponse)
def create_address(
    address: AddressCreate,
    service: AddressService = Depends(get_address_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.create(address.model_dump())


@app.get("/users", response_model=list[UserResponse])
def get_users(service: UserService = Depends(get_user_service)):
    return service.list()


@app.get("/orders", response_model=list[OrderResponse])
def get_orders(service: OrderService = Depends(get_order_service)):
    return service.list()


@app.get("/items", response_model=list[ItemResponse])
def get_items(service: ItemService = Depends(get_item_service)):
    return service.list()


@app.get("/addresses", response_model=list[AddressResponse])
def get_addresses(service: AddressService = Depends(get_address_service)):
    return service.list()


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, service: UserService = Depends(get_user_service)):
    return service.get(user_id)


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, service: OrderService = Depends(get_order_service)):
    return service.get(order_id)


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, service: ItemService = Depends(get_item_service)):
    return service.get(item_id)


@app.get("/addresses/{address_id}", response_model=AddressResponse)
def get_address(
    address_id: int,
    service: AddressService = Depends(get_address_service),
):
    return service.get(address_id)


@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserCreate,
    service: UserService = Depends(get_user_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.update_user(user_id, user.model_dump())


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order: OrderCreate,
    service: OrderService = Depends(get_order_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.update(order_id, order.model_dump())


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    item: ItemCreate,
    service: ItemService = Depends(get_item_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.update(item_id, item.model_dump())


@app.put("/addresses/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: int,
    address: AddressCreate,
    service: AddressService = Depends(get_address_service),
    current_user: UserModel = Depends(get_current_user),
):
    return service.update(address_id, address.model_dump())


@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: UserModel = Depends(get_current_user),
):
    service.delete(user_id)
    return {"message": "User deleted successfully"}


@app.delete("/orders/{order_id}")
def delete_order(
    order_id: int,
    service: OrderService = Depends(get_order_service),
    current_user: UserModel = Depends(get_current_user),
):
    service.delete(order_id)
    return {"message": "Order deleted successfully"}


@app.delete("/items/{item_id}")
def delete_item(
    item_id: int,
    service: ItemService = Depends(get_item_service),
    current_user: UserModel = Depends(get_current_user),
):
    service.delete(item_id)
    return {"message": "Item deleted successfully"}


@app.delete("/addresses/{address_id}")
def delete_address(
    address_id: int,
    service: AddressService = Depends(get_address_service),
    current_user: UserModel = Depends(get_current_user),
):
    service.delete(address_id)
    return {"message": "Address deleted successfully"}
