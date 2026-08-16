"""Seguridad: hashing de contraseñas, JWT, roles y auditoría."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.audit import AuditLog
from models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

# Matriz de permisos por rol (RBAC).
ROLE_PERMISSIONS = {
    "admin": ["*"],
    "medico": ["patients:read", "patients:write", "clinical:*", "appointments:*", "dental:read"],
    "odonto": ["patients:read", "patients:write", "clinical:*", "appointments:*", "dental:*", "billing:read"],
    "recepcion": ["patients:read", "patients:write", "appointments:*", "billing:read"],
    "enfermera": ["patients:read", "clinical:read", "clinical:write", "vitals:*"],
    "caja": ["billing:*", "patients:read", "inventory:read"],
    "staff": ["patients:read"],
}


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(sub: str, tenant_id: int, role: str, expires_minutes: Optional[int] = None) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": sub, "tenant_id": tenant_id, "role": role, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado") from exc


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Usuario no autenticado o inactivo")
    return user


def user_has_permission(user: User, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(user.role, [])
    if "*" in perms:
        return True
    if permission in perms:
        return True
    # permisos con comodín por módulo: clinical:* -> clinical:write
    module = permission.split(":")[0]
    return f"{module}:*" in perms


def require_permission(permission: str):
    def dependency(user: User = Depends(get_current_user)):
        if not user_has_permission(user, permission):
            raise HTTPException(status_code=403, detail=f"Permiso denegado: {permission}")
        return user
    return dependency


def get_tenant_id(request: Request, current_user: User = Depends(get_current_user)) -> int:
    """El tenant se deriva del usuario autenticado (más seguro que una cabecera).
    Se acepta x-tenant-id sólo si coincide con el del usuario, o si es admin."""
    header = request.headers.get(settings.TENANT_HEADER)
    if header:
        try:
            header_tenant = int(header)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="tenant inválido") from exc
        if not current_user.is_superuser and header_tenant != current_user.tenant_id:
            raise HTTPException(status_code=403, detail="No puede acceder a otro tenant")
        return header_tenant
    return current_user.tenant_id


def compute_hash(data: dict) -> str:
    """Sello de integridad simple para logs/firmas (SHA-256 con sal del servidor)."""
    raw = json.dumps(data, sort_keys=True, default=str, ensure_ascii=False) + settings.SECRET_KEY
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def write_audit(db: Session, *, user: Optional[User], action: str, entity: str,
                entity_id=None, request: Optional[Request] = None, details=None) -> AuditLog:
    ip = request.client.host if request and request.client else None
    data = {
        "tenant_id": user.tenant_id if user else None,
        "user_id": user.id if user else None,
        "action": action,
        "entity": entity,
        "entity_id": str(entity_id) if entity_id is not None else None,
        "details": details,
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    log = AuditLog(
        tenant_id=user.tenant_id if user else None,
        user_id=user.id if user else None,
        user_email=user.email if user else None,
        action=action,
        entity=entity,
        entity_id=str(entity_id) if entity_id is not None else None,
        ip=ip,
        details=json.dumps(details, ensure_ascii=False, default=str) if details is not None else None,
        hash=compute_hash(data),
    )
    db.add(log)
    return log
