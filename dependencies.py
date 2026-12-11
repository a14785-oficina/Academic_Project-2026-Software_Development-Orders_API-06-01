from models import db
from sqlalchemy.orm import sessionmaker

def get_session():
    # Abrir uma sessão na base de dados
    session = None
    try:
        Session = sessionmaker(bind=db)
        session = Session()
        yield session # Fechar a sessão após o uso
    finally:
        if session is not None:
            session.close()