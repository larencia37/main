from datetime import datetime
from pydantic import BaseModel


class Message(BaseModel):
    message: str


class AuditLogRead(BaseModel):
    id: int
    tenant_id: int | None = None
    user_id: int | None = None
    user_email: str | None = None
    action: str
    entity: str
    entity_id: str | None = None
    ip: str | None = None
    details: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True
