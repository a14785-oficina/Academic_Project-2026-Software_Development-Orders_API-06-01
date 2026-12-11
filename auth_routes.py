from fastapi import APIRouter, Depends, HTTPException
from models import User, db
from sqlalchemy.orm import sessionmaker
from dependencies import get_session
from main import CRYPT_CONTEXT, ALGORITHM, SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES
from schemas import UserSchema, LoginSchema
from jose import jwt, JWTError
from datetime import datetime, timedelta, timedelta, timezone

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/")  # http://127.0.0.1:8000/auth/
async def index():
    return {"message": "Auth router begins here"}

def create_token(user_id: int):
    expiration_date = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    dic_info = {"sub": str(user_id), "exp": expiration_date} # Criar um dicionário com as informações do token, incluindo o ID do usuário e a data de expiração
    encoded_jwt = jwt.encode(dic_info, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(email: str, password: str, session = Depends(get_session)):
    user = session.query(User).filter(User.email == email).first()
    if not user:
        return False
    elif not CRYPT_CONTEXT.verify(password, user.password):
        return False
    return True


@auth_router.post("/register")  # http://127.0.0.1:8000/auth/register
async def register(user_schema: UserSchema, session=Depends(get_session)):

    # Saber se já tenho na tabela de utilizadores um utilizador
    # com este email
    user = (
        session.query(User)
        .filter(
            (User.__table__.c.name == user_schema.name)
            | (User.__table__.c.email == user_schema.email)
        )
        .first()
    )

    if user:  # Se já existe o utilizador
        raise HTTPException(
            status_code=400, detail="User with this email address already exists"
        )
    else:
        password_crypt = CRYPT_CONTEXT.hash(user_schema.password)
        new_user = User(
            user_schema.name,
            user_schema.email,
            password_crypt if user_schema.active is not None else None,
            user_schema.active if user_schema.active is not None else False,
            user_schema.admin if user_schema.admin is not None else False,
        )
        session.add(new_user)
        session.commit()
        session.close()
        return {"message": "User registered with success", "status_code": 201}

@auth_router.post("/login")  # http://127.0.0.1:8000/auth/login
async def login(data_login: LoginSchema, session=Depends(get_session)):
    user = authenticate_user(data_login.email, data_login.password, session)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    else:
        acess_token = create_token(user_id=user.id)
        return {"message": "User logged in with success", "access_token": acess_token, "token_type": "bearer"}, 200