from pydantic import BaseModel


class UserCreate(BaseModel):
    username: str
    email: str
    age: int | None = None
    password: str | None = None


class UserResponse(BaseModel):
    model_config = {"from_attributes": True}

    user_id: int
    username: str
    email: str
    age: int | None = None


class OrderCreate(BaseModel):
    quantity: int
    user_id: int
    product_id: int


class OrderResponse(BaseModel):
    model_config = {"from_attributes": True}

    order_id: int
    quantity: int
    user_id: int
    product_id: int


class ItemCreate(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


class ItemResponse(BaseModel):
    model_config = {"from_attributes": True}

    item_id: int
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


class AddressCreate(BaseModel):
    street: str
    city: str
    state: str
    pincode: int
    user_id: int


class AddressResponse(BaseModel):
    model_config = {"from_attributes": True}

    address_id: int
    street: str
    city: str
    state: str
    pincode: int
    user_id: int


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
