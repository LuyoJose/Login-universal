# app/core/security.py
from datetime import datetime, timedelta
import uuid
import jwt

from passlib.context import CryptContext
from app.core.config import settings
from app.db.redis_client import r

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain_password: str) -> str:
    return pwd_context.hash(plain_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_jwt_token(subject: int, roles: list = None, permisos: list = None):
    """
    Crea un JWT con claims: sub, roles, permisos, iat, exp, jti.
    Guarda jti en Redis con TTL.
    Retorna (token, jti)
    """
    roles = roles or []
    permisos = permisos or []

    jti = uuid.uuid4().hex
    now = datetime.utcnow()
    expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": str(subject),
        "roles": roles,
        "permisos": permisos,
        "iat": now.timestamp(),
        "exp": expire.timestamp(),
        "jti": jti
    }

    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    ttl = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    r.setex(f"jwt:{jti}", ttl, str(subject))
    return token, jti

def decode_jwt_token(token: str):
    """
    Decodifica el token y valida firma/exp.
    No valida jti en Redis aquí (lo hace la dependencia).
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise
    except jwt.InvalidTokenError:
        raise

def revoke_token_by_jti(jti: str):
    return r.delete(f"jwt:{jti}")  # devuelve número de keys borradas
