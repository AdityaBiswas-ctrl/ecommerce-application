from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.model import AddressModel, ItemModel, OrderModel, UserModel
from app.schemas import (
    AddressCreate,
    AddressResponse,
    ItemCreate,
    ItemResponse,
    OrderCreate,
    OrderResponse,
    UserCreate,
    UserResponse,
    TokenResponse,
)
from app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

app = FastAPI()


@app.post("/auth/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if not user.password:
        raise HTTPException(status_code=400, detail="Password is required")

    existing = db.query(UserModel).filter(
        (UserModel.username == user.username) | (UserModel.email == user.email)
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Username or email already exists")

    new_user = UserModel(
        username=user.username,
        email=user.email,
        age=user.age,
        hashed_password=hash_password(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/auth/login", response_model=TokenResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(UserModel).filter(UserModel.email == form_data.username).first()
    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(user.email))


@app.get("/auth/me", response_model=UserResponse)
def get_me(current_user: UserModel = Depends(get_current_user)):
    return current_user



@app.post("/users", response_model=UserResponse)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    user_data = user.model_dump(exclude={"password"})
    if user.password:
        user_data["hashed_password"] = hash_password(user.password)
    new_user = UserModel(**user_data)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.post("/orders", response_model=OrderResponse)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    new_order = OrderModel(**order.model_dump())

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


@app.post("/items", response_model=ItemResponse)
def create_item(
    item: ItemCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    new_item = ItemModel(**item.model_dump())

    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    return new_item


@app.post("/addresses", response_model=AddressResponse)
def create_address(
    address: AddressCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    new_address = AddressModel(**address.model_dump())

    db.add(new_address)
    db.commit()
    db.refresh(new_address)

    return new_address




@app.get("/users", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):

    return db.query(UserModel).all()


@app.get("/orders", response_model=list[OrderResponse])
def get_orders(db: Session = Depends(get_db)):

    return db.query(OrderModel).all()


@app.get("/items", response_model=list[ItemResponse])
def get_items(db: Session = Depends(get_db)):

    return db.query(ItemModel).all()


@app.get("/addresses", response_model=list[AddressResponse])
def get_addresses(db: Session = Depends(get_db)):

    return db.query(AddressModel).all()


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):

    user = db.query(UserModel).filter(UserModel.user_id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):

    order = db.query(OrderModel).filter(OrderModel.order_id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):

    item = db.query(ItemModel).filter(
        ItemModel.item_id == item_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    return item


@app.get("/addresses/{address_id}", response_model=AddressResponse)
def get_address(address_id: int, db: Session = Depends(get_db)):

    address = db.query(AddressModel).filter(
        AddressModel.address_id == address_id
    ).first()

    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    return address



@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    db_user = db.query(UserModel).filter(
        UserModel.user_id == user_id
    ).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    for key, value in user.model_dump(exclude={"password"}).items():
        setattr(db_user, key, value)
    if user.password:
        db_user.hashed_password = hash_password(user.password)

    db.commit()
    db.refresh(db_user)

    return db_user


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order: OrderCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    db_order = db.query(OrderModel).filter(
        OrderModel.order_id == order_id
    ).first()

    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")

    for key, value in order.model_dump().items():
        setattr(db_order, key, value)

    db.commit()
    db.refresh(db_order)

    return db_order


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    item: ItemCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    db_item = db.query(ItemModel).filter(
        ItemModel.item_id == item_id
    ).first()

    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    for key, value in item.model_dump().items():
        setattr(db_item, key, value)

    db.commit()
    db.refresh(db_item)

    return db_item


@app.put("/addresses/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: int,
    address: AddressCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    db_address = db.query(AddressModel).filter(
        AddressModel.address_id == address_id
    ).first()

    if not db_address:
        raise HTTPException(status_code=404, detail="Address not found")

    for key, value in address.model_dump().items():
        setattr(db_address, key, value)

    db.commit()
    db.refresh(db_address)

    return db_address


@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    user = db.query(UserModel).filter(
        UserModel.user_id == user_id
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}


@app.delete("/orders/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    order = db.query(OrderModel).filter(
        OrderModel.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    db.delete(order)
    db.commit()

    return {"message": "Order deleted successfully"}


@app.delete("/items/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    item = db.query(ItemModel).filter(
        ItemModel.item_id == item_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(item)
    db.commit()

    return {"message": "Item deleted successfully"}


@app.delete("/addresses/{address_id}")
def delete_address(
    address_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user),
):

    address = db.query(AddressModel).filter(
        AddressModel.address_id == address_id
    ).first()

    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    db.delete(address)
    db.commit()

    return {"message": "Address deleted successfully"}