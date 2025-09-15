import uuid, datetime, jwt
from app.core.config import settings
from app.db.redis_client import r

def create_access_token(subject: int, data: dict):
    jti = uuid.uuid4().hex
    now = datetime.datetime.utcnow()
    expire = now + datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": subject,
        "roles": data.get("roles", []),
        "permisos": data.get("permisos", []),
        "iat": now,
        "exp": expire,
        "jti": jti
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    # Guardar jti en redis con TTL en segundos
    ttl = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    r.setex(f"jwt:{jti}", ttl, str(subject))
    return token, jti
