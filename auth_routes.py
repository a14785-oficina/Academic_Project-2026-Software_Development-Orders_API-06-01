from fastapi import APIRouter
from models import User, db
from sqlalchemy.orm import sessionmaker

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/")  # http://127.0.0.1:8000/auth/
async def index():
    return {"message": "Auth router begins here"}

@auth_router.post("/register")  # http://127.0.0.1:8000/auth/register
async def register(name: str, email: str, password: str):
    # Abrir uma sessão de banco de dados
    Session = sessionmaker(bind=db)
    session = Session()

    # Check if user already exists
    user = session.query(User).filter((User.name == name) | (User.email == email)).first()
    if user:
        session.close()
        return {"message": "User already exists"}

    # Add the user to the database
    user = User(name=name, email=email, password=password)
    session.add(user)
    session.commit()
    session.close()

    # Saber se já existe na tabela users um usuário com o mesmo nome ou email, se sim, retornar uma mensagem de erro, caso contrário, adicionar o usuário na tabela users e retornar uma mensagem de sucesso.
        if user: # Se já existe um usuário com o mesmo nome ou email
            session.close()
            return {"message": "User already exists"}
        else: # Se não existe um usuário com o mesmo nome ou email
            session.add(user)
            session.commit()
            session.close()
            return {"message": "User registered successfully"}