# app/crud/user.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.user import User
from app.models.role import Role
from app.models.permiso import Permiso
from app.core.security import hash_password

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, username: str, password: str, email: str = None, is_active: bool = True):
    hashed = hash_password(password)
    user = User(username=username, hashed_password=hashed, email=email, is_active=is_active)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_roles_for_user(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)
    if not user:
        return []
    return [r.name for r in user.roles]

def get_permisos_for_user(db: Session, user_id: int):
    """
    Devuelve permisos agregados por roles del usuario.
    """
    user = get_user_by_id(db, user_id)
    if not user:
        return []
    permisos = set()
    for role in user.roles:
        for p in role.permisos:
            permisos.add(p.name)
    return list(permisos)

# Opcional: asignar rol
def add_role_to_user(db: Session, user: User, role_name: str):
    role = db.query(Role).filter(Role.name == role_name).first()
    if not role:
        role = Role(name=role_name)
        db.add(role)
        db.commit()
        db.refresh(role)
    user.roles.append(role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
