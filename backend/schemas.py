from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import datetime

class ProductCreate(BaseModel):
    """What the admin must send to add a product."""
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)
    image_url: str | None = None
    category: str = Field(default="General", min_length=1, max_length=100)
    brand: str | None = Field(default=None, max_length=100)


class ProductUpdate(BaseModel):
    """For changes: every field is optional."""
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    image_url: str | None = None
    category: str | None = Field(default=None, min_length=1, max_length=100)
    brand: str | None = Field(default=None, max_length=100)


class ProductOut(BaseModel):
    """What the shop shows to customers."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: float
    stock: int
    image_url: str | None
    category: str
    brand: str | None


class CategoryOut(BaseModel):
    """One aisle and how many products are in it."""
    name: str
    count: int

    
class UserCreate(BaseModel):
    """What a new customer sends to sign up."""
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    """What we show about a user. Never the password!"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    is_admin: bool


class Token(BaseModel):
    """The wristband we hand out."""
    access_token: str
    token_type: str = "bearer"

# ---------- Cart ----------
class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1, le=100)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=100)


class CartItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantity: int
    product: ProductOut


class CartOut(BaseModel):
    items: list[CartItemOut]
    total: float


# ---------- Orders ----------
class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    price_at_purchase: float
    product: ProductOut


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    total: float
    status: str
    created_at: datetime
    items: list[OrderItemOut]