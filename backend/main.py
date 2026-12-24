from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from database import engine, get_db
from auth import hash_password, verify_password, create_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError
from auth import decode_access_token

import models
import schemas
from database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

security = HTTPBearer(auto_error=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="로그인이 필요합니다."
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])

    except (InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="유효하지 않은 토큰입니다."
        )

    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="사용자를 찾을 수 없습니다."
        )

    return user

def require_admin(user = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="관리자 권한이 필요합니다."
        )

    return user

@app.get("/products")
def get_products(db = Depends(get_db)):
    products = db.query(models.Product).all()
    
    return products

@app.post("/products", dependencies=[Depends(require_admin)])
def create_product(product: schemas.ProductCreate, db = Depends(get_db)):
    new_product = models.Product(
        name=product.name,
        price=product.price,
        category=product.category
    )

    db.add(new_product)
    db.commit()

    return new_product

@app.put("/products/{product_id}", dependencies=[Depends(require_admin)])
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db = Depends(get_db)
):
    db_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if db_product is None:
        return {"message": "상품을 찾을 수 없습니다."}

    db_product.name = product.name
    db_product.price = product.price
    db_product.category = product.category

    db.commit()
    db.refresh(db_product)

    return db_product

@app.delete("/products/{product_id}", dependencies=[Depends(require_admin)])
def delete_product(
    product_id: int,
    db = Depends(get_db)
):
    db_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if db_product is None:
        return {"message": "상품을 찾을 수 없습니다."}

    db.delete(db_product)
    db.commit()

    return {"message": "상품이 삭제되었습니다."}

@app.get("/products/{product_id}")
def get_product(
    product_id: int,
    db = Depends(get_db)
):
    db_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if db_product is None:
        return {"message": "상품을 찾을 수 없습니다."}

    return db_product

@app.post("/register", status_code=201)
def register_user(user: schemas.UserCreate, db = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="이미 가입된 이메일입니다."
        )

    new_user = models.User(
        email=user.email,
        hashed_password=hash_password(user.password),
        role="user"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "회원가입이 완료되었습니다.",
        "id": new_user.id,
        "email": new_user.email
    }

@app.post("/login")
def login_user(user: schemas.UserLogin, db = Depends(get_db)):
    db_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if not db_user or not verify_password(
        user.password, db_user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="이메일 또는 비밀번호가 올바르지 않습니다."
        )

    access_token = create_access_token(db_user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }