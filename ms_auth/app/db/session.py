from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.base import Base  # 👈 importa tu Base
import redis

# SQLAlchemy engine
engine = create_engine(settings.DATABASE_URL, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Inicializar Redis
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

# Crear tablas automáticamente (sin Alembic)
def init_db():
    Base.metadata.create_all(bind=engine)
