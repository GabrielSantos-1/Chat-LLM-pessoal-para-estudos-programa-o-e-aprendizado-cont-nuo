import os
from dotenv import load_dotenv
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# =========================
# Gerenciamento de Caminhos
# =========================
# Centraliza a raiz do projeto para evitar erros de diretório no Linux
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Override=True garante que mudanças no .env sejam lidas sem reiniciar o SO
load_dotenv(dotenv_path=ENV_PATH, override=True)

# =========================
# OpenAI - Configuração de Acesso (Plano C)
# =========================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# VINCULAÇÃO DE PROJETO: Essencial para resolver o erro 403 (Project mismatch)
# Pegue o ID que começa com 'proj_' no seu painel OpenAI
OPENAI_PROJECT_ID = os.getenv("OPENAI_PROJECT_ID", "proj_yJ10LqUsWMWCsL8sSX6Uhhd2")

# MODELO: gpt-4o é o padrão estável para visão após seu depósito de $10
MODEL_DEFAULT = os.getenv("MODEL_DEFAULT", "gpt-4o")

# Validação Crítica: O sistema não deve iniciar em estado inconsistente
if not OPENAI_API_KEY or "SUA_CHAVE" in OPENAI_API_KEY:
    raise RuntimeError("FALHA CRÍTICA: OPENAI_API_KEY inválida ou ausente no .env")

# =========================
# Parâmetros de Memória e DB
# =========================
MAX_SHORT_MEMORY = int(os.getenv("MAX_SHORT_MEMORY", 10))
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'chatllm.db'}")

# Configuração do Engine: otimizado para SQLite e concorrência FastAPI
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# =========================
# Injeção de Dependência
# =========================
def get_db() -> Session:
    """Gerenciador de contexto para sessões do SQLAlchemy."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
