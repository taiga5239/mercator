from dataclasses import dataclass, field
from typing import List
import datetime
from flask_login import UserMixin  # ← добавляем импорт

@dataclass
class CartItem:
    name: str = ""
    brand: str = ""
    size: str = ""
    price: float = 0.0
    quantity: int = 1
    img: str = ""

@dataclass
class FavoriteItem:
    name: str = ""
    brand: str = ""
    price: float = 0.0
    img: str = ""

@dataclass
class OrderItem:
    id: str = ""
    date: str = ""
    items: List[str] = field(default_factory=list)
    total: float = 0.0
    status: str = ""

class Cart:
    def __init__(self):
        self.items = []

class Favorites:
    def __init__(self):
        self.items = []

class PurchaseHistory:
    def __init__(self):
        self.orders = []

# Теперь наследуем от UserMixin!
class CustomerItem(UserMixin):
    def __init__(self, id=0, first_name="", last_name="", phone="", email="", password=""):
        self.id = id  # UserMixin требует, чтобы был атрибут id
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.email = email
        self.password = password
        self.registration_date = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        self.cart = Cart()
        self.favorites = Favorites()
        self.history = PurchaseHistory()

class CustomerBook:
    def __init__(self):
        self.items = {}
        self.maxID = 0
