from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ProductCreate(BaseModel):
    """What the admin must send to add a toy."""
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: float = Field(gt=0)            # must be more than 0
    stock: int = Field(default=0, ge=0)   # can't be negative
    image_url: str | None = None


class ProductUpdate(BaseModel):
    """For changes: every field is optional."""
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    image_url: str | None = None


class ProductOut(BaseModel):
    """What the shop shows to customers."""
    model_config = ConfigDict(from_attributes=True)  # lets it read database rows

    id: int
    name: str
    description: str | None
    price: float
    stock: int
    image_url: str | None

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