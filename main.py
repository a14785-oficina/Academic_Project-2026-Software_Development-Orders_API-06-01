from fastapi import FastAPI
from passlib.context import CryptContext
from dotenv import load_dotenv
import os

load_dotenv()  # Carregar as variáveis de ambiente do arquivo .env
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES") or "30") # Tempo de expiração do token de acesso em minutos. Sendo "os.getenv" uma função que lê o valor da variável de ambiente "ACCESS_TOKEN_EXPIRE_MINUTES"
CRYPT_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI()

from auth_routes import auth_router
from order_routes import orders_router

# Rotas
app.include_router(auth_router)  # http://127.0.0.1:8000/auth
app.include_router(orders_router)  # http://127.0.0.1:8000/orders
