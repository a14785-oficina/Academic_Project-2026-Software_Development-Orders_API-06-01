# Bibliotecas da aplicação

pip install fastapi uvicorn sqlalchemy passlib[crypt] python-jose[cryptography] python-dotenv python-multipart

# Executar a aplicação

uvicorn main:app --reload

# Configuraçãi de alembic

## Módulo para migrar classes para a base de dados

pip install alembic
alembic init alembic

No ficheiro alembic.ini, modifica a base de dados (sqlalchemy.url)
No ficheiro env.py, importar a variavel Base

import sys
import os
sys.path.append(os.abspath(os.path.join(os.path.dirname(**file**), "..")))

Ainda no ficheiro env.py, antes da linha target_metadata:
from models import Base
target_metadata = Base.metadata

# Criar o ficheiro de migração

alembic revision --autogenerate -m "MigrarTabelasBase"

# Executar a migração

alembic upgrade head
