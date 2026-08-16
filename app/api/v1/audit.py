from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.audit import AuditLog
from models.user import User
from schemas.common import AuditLogRead
from security import get_current_user, get_tenant_id, require_permission

router = APIRouter(prefix="/audit")


@router.get("/logs", response_model=list[AuditLogRead])
def list_logs(limit: int = 200, db: Session = Depends(get_db),
              tenant_id: int = Depends(get_tenant_id),
              user: User = Depends(require_permission("admin"))):
    # Solo admin (permiso "*") puede ver la bitácora
    return (db.query(AuditLog)
            .filter(AuditLog.tenant_id == tenant_id)
            .order_by(AuditLog.created_at.desc()).limit(limit).all())
