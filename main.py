from fastapi import FastAPI
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    field_validator,
    model_validator,
    computed_field
)
from typing import Optional
import re
import json

app = FastAPI()

# 1. Basic model
class Book(BaseModel):
    title: str
    author: str
    year: int

book = Book(title="Habits", author="James", year=2008)


class Movie(BaseModel):
    name: str
    director: str
    duration_minutes: int

# xato qiymat (duration_minutes string)
# movie = Movie(name="Inception", director="Nolan", duration_minutes="two hours")


# 2. Automatic conversion
class UserAge(BaseModel):
    age: int

user_age = UserAge(age="25")  # string -> int


class ProductPrice(BaseModel):
    price: float

product_price = ProductPrice(price="19.99")  # string -> float


# 3. list, dict, set
class ShoppingCart(BaseModel):
    items: list[str]

cart = ShoppingCart(items=["apple", "banana", "orange"])


class Inventory(BaseModel):
    stock: dict[str, int]

inventory = Inventory(stock={"apple": 10, "banana": 5})


class UniqueTags(BaseModel):
    tags: set[str]

tags = UniqueTags(tags=["fast", "fast", "api"])


# 4. Required va optional
class Person(BaseModel):
    name: str
    nickname: Optional[str] = None


class Car(BaseModel):
    make: str
    model: str
    color: str = "black"


# 5. Email validation
class Customer(BaseModel):
    email: EmailStr

# Customer(email="wrong-email")


class Employee(BaseModel):
    email: EmailStr
    work_email: EmailStr


# 6. Field constraints
class Product(BaseModel):
    price: int = Field(gt=0)


class User(BaseModel):
    username: str = Field(pattern=r"^[a-zA-Z0-9_]+$")


class Review(BaseModel):
    rating: int = Field(ge=1, le=5)


# 7. Required + constraint
class Profile(BaseModel):
    name: str
    bio: Optional[str] = None
    age: int = Field(gt=18)


class Order(BaseModel):
    id: int
    status: str = "pending"
    total: float = Field(gt=0)


# 8. field_validator
class PersonYear(BaseModel):
    birth_year: int

    @field_validator("birth_year")
    @classmethod
    def check_year(cls, v):
        if v <= 1900:
            raise ValueError("1900 yildan katta bo'ishi kerak")
        return v


class ProductLimit(BaseModel):
    price: int

    @field_validator("price")
    @classmethod
    def check_price(cls, v):
        if v > 1000:
            print("Ogohlantirish: narx juda katta")
        return v


# 9. model_validator
class Event(BaseModel):
    start_date: int
    end_date: int

    @model_validator(mode="before")
    @classmethod
    def check_dates(cls, values):
        if values["end_date"] <= values["start_date"]:
            raise ValueError("Tugash sanasi boshlanishdan keyin bo‘lishi kerak")
        return values


class Transaction(BaseModel):
    amount: int
    currency: str

    @model_validator(mode="after")
    def check_amount(self):
        if self.amount < 0:
            raise ValueError("Amount manfiy bo‘lishi mumkin emas")
        return self


# 10. Nested models
class Address(BaseModel):
    street: str
    city: str
    zipcode: str


class UserNested(BaseModel):
    name: str
    email: EmailStr
    address: Address


class Item(BaseModel):
    name: str
    price: int


class OrderNested(BaseModel):
    user: UserNested
    items: list[Item]


# 11. model_dump
class UserDump(BaseModel):
    name: str
    email: EmailStr
    password: str


u = UserDump(name="Ali", email="ali@mail.com", password="1234")
print(u.model_dump(include={"name", "email"}))


class OrderDump(BaseModel):
    id: int
    user: str
    items: list[str]
    discount: Optional[int] = None

o = OrderDump(id=1, user="Ali", items=["book"])
print(o.model_dump_json(exclude_none=True))


# 12. Alias
class UserAlias(BaseModel):
    first_name: str = Field(alias="fName")

    model_config = {
        "populate_by_name": True
    }

ua = UserAlias(fName="Ali")
print(ua.model_dump(by_alias=True))


class ProductAlias(BaseModel):
    product_id: int = Field(alias="pid")

    model_config = {
        "populate_by_name": True
    }


# 13. computed_field
class Rectangle(BaseModel):
    width: int
    height: int

    @computed_field
    @property
    def area(self) -> int:
        return self.width * self.height


class Invoice(BaseModel):
    unit_price: int
    quantity: int

    @computed_field
    @property
    def total_price(self) -> int:
        return self.unit_price * self.quantity


# 14. Model_config
class UserForbid(BaseModel):
    name: str

    model_config = {
        "extra": "forbid"
    }


class ProductStrict(BaseModel):
    price: int

    model_config = {
        "strict": True
    }


class ConfigTest(BaseModel):
    name: str

    model_config = {
        "frozen": True
    }


# 15. model_validate
class PersonValidate(BaseModel):
    name: str
    age: int

json_data = '{"name":"Ali","age":20}'
p = PersonValidate.model_validate_json(json_data)


class OtherUser:
    def __init__(self, name, age):
        self.name = name
        self.age = age


class UserFromAttr(BaseModel):
    name: str
    age: int

    model_config = {
        "from_attributes": True
    }

ou = OtherUser("Ali", 22)
ufa = UserFromAttr.model_validate(ou)


# 16. Custom types
class Color(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if v not in ["red", "green", "blue"]:
            raise ValueError("Ruxsat etilmagan rang")
        return v


class PhoneNumber(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not re.match(r"^\+?\d+$", v):
            raise ValueError("Telefon raqami noto‘g‘ri")
        return v


# 17. Custom error messages
class AgeCheck(BaseModel):
    age: int

    @field_validator("age")
    @classmethod
    def age_limit(cls, v):
        if v < 18:
            raise ValueError("Foydalanuvchi 18 yoshdan kichik bo‘la olmaydi")
        return v


class UsernameCheck(BaseModel):
    username: str = Field(
        pattern=r"^[a-zA-Z0-9]+$",
        description="Foydalanuvchi nomi faqat harflar va raqamlardan iborat bo‘lishi kerak"
    )
