from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.tenant import Tenant
from models.user import User
from schemas.user import LoginResponse, UserCreate, UserRead
from security import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
    write_audit,
)

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=201)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Registro de usuario. En producción debe restringirse o hacerse vía invitación."""
    if db.query(User).filter(User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="El correo ya está registrado")
    if user_in.role not in ("admin", "medico", "odonto", "recepcion", "enfermera", "caja", "staff"):
        raise HTTPException(status_code=400, detail="Rol inválido")

    # Si no existe ningún tenant, crear uno por defecto
    tenant = db.query(Tenant).first()
    if not tenant:
        tenant = Tenant(
            name="Clínica Principal",
            legal_name="Clínica Principal C.A.",
            rif="J-00000000-0",
        )
        db.add(tenant)
        db.flush()

    user = User(
        email=user_in.email.lower(),
        full_name=user_in.full_name,
        hashed_password=hash_password(user_in.password),
        role=user_in.role,
        specialty=user_in.specialty,
        license_number=user_in.license_number,
        tenant_id=tenant.id,
        is_superuser=user_in.role == "admin",
    )
    db.add(user)
    write_audit(db, user=user, action="register", entity="user", entity_id=user.email, details={"role": user.role})
    db.commit()
    db.refresh(user)
    return user


@router.post("/token", response_model=LoginResponse)
def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username.lower()).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        write_audit(db, user=user, action="login_failed", entity="auth", entity_id=form_data.username, request=request)
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales incorrectas")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Usuario inactivo")
    token = create_access_token(user.email, user.tenant_id, user.role)
    write_audit(db, user=user, action="login", entity="auth", entity_id=user.email, request=request)
    db.commit()
    return LoginResponse(access_token=token, user=UserRead.model_validate(user))


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)):
    return current_user
