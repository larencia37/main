from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.user import UserRead
from security import get_current_user, get_tenant_id, require_permission

router = APIRouter(prefix="/users")


@router.get("/providers", response_model=list[UserRead])
def list_providers(db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("appointments:read"))):
    return (db.query(User)
            .filter(User.tenant_id == tenant_id, User.is_active == True,
                    User.role.in_(["medico", "odonto", "admin"]))
            .order_by(User.full_name).all())
