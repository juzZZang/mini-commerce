from pydantic import BaseModel

class ProductCreate(BaseModel):
    name: str
    price: int
    category: str

class ProductUpdate(BaseModel):
    name :str
    price: int
    category: str

class UserCreate(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str