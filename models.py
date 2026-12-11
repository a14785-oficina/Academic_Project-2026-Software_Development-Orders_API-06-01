from sqlalchemy import (
    create_engine,
    Column,
    String,
    Integer,
    Float,
    Boolean,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base # ORM - Object Relational Mapping

Base = declarative_base()
db = create_engine("sqlite:///database.db")


# Class User (id, username, email, password, is_active)
class User(Base):
    __tablename__ = "users"
    id = Column("id", Integer, primary_key=True, autoincrement=True)
    username = Column("username", String, unique=True, nullable=False)
    email = Column("email", String, unique=True, nullable=False)
    password = Column("password", String, nullable=False)
    is_active = Column("is_active", Boolean, default=True)

    def __init__(self, username, email, password, active=True, admin=False):
        self.username = username
        self.email = email
        self.password = password
        self.is_active = active
        self.is_admin = admin


# Class Order (id, user, status, price)
class Order(Base):
    __tablename__ = "orders"
    id = Column("id", Integer, primary_key=True, autoincrement=True)
    user = Column("user", Integer, ForeignKey("users.id"), nullable=False)
    email = Column("email", String, nullable=False)
    status = Column("status", String, nullable=False)
    price = Column("price", Float, nullable=False)

    def __init__(self, user, email, status, price=0):
        self.user = user
        self.email = email
        self.status = status
        self.price = price


# Itens = relationship("OrderItem", back_populates="order")


# Class OrderItem (id, order, flavor, size, quantity)
class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column("id", Integer, primary_key=True, autoincrement=True)
    order = Column("order", Integer, ForeignKey("orders.id"), nullable=False)
    flavor = Column("flavor", String, nullable=False)
    size = Column("size", String, nullable=False)
    quantity = Column("quantity", Integer, nullable=False)

    def __init__(self, order, flavor, size, quantity):
        self.order = order
        self.unit_price = self.get_unit_price(flavor, size)
        self.flavor = flavor
        self.size = size
        self.quantity = quantity
