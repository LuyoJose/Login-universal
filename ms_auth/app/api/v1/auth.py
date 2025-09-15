from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from app.crud.user import get_user_by_username
from app.utils.password import verify_password
from app.services.auth_service import create_access_token
from app.core.config import settings
from app.db.redis_client import r
from jose import jwt
from app.db.session import get_db

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    user = get_user_by_username(db, form_data.username)
    if not user or not user.is_active or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    roles = [r.name for r in user.roles]
    permisos = []  # consulta según tu esquema
    token, jti = create_access_token(user.id, {"roles": roles, "permisos": permisos})
    return {"access_token": token, "token_type": "bearer"}

@router.post("/logout")
def logout(token: str = Depends(oauth2_scheme)):
    # decodificar token, obtener jti y borrarlo de redis
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    jti = payload.get("jti")
    if jti:
        r.delete(f"jwt:{jti}")
    return {"msg": "Logged out"}
