from sqlalchemy import Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base, engine


class UserModel(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=True)
    hashed_password = Column(String, nullable=True)
    orders = relationship("OrderModel", back_populates="user")
    addresses = relationship("AddressModel", back_populates="user")


class OrderModel(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    quantity = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    product_id = Column(Integer, ForeignKey("items.item_id"))
    user = relationship("UserModel", back_populates="orders")
    item = relationship("ItemModel", back_populates="orders")


class ItemModel(Base):
    __tablename__ = "items"

    item_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    tax = Column(Float, nullable=True)
    orders = relationship("OrderModel", back_populates="item")


class AddressModel(Base):
    __tablename__ = "addresses"

    address_id = Column(Integer, primary_key=True, index=True)
    street = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    pincode = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    user = relationship("UserModel", back_populates="addresses")


Base.metadata.create_all(bind=engine)
