from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.inventory import InventoryItem, InventoryMovement
from models.user import User
from schemas.inventory import (
    InventoryItemCreate,
    InventoryItemRead,
    InventoryItemUpdate,
    MovementCreate,
    MovementRead,
)
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter(prefix="/inventory")


@router.post("/items", response_model=InventoryItemRead, status_code=201)
def create_item(payload: InventoryItemCreate, request: Request, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("inventory:write"))):
    item = InventoryItem(tenant_id=tenant_id, **payload.model_dump())
    db.add(item)
    write_audit(db, user=user, action="create", entity="inventory_item", request=request)
    db.commit()
    db.refresh(item)
    return item


@router.get("/items", response_model=list[InventoryItemRead])
def list_items(low_stock: bool = False, db: Session = Depends(get_db),
               tenant_id: int = Depends(get_tenant_id),
               user: User = Depends(require_permission("inventory:read"))):
    q = db.query(InventoryItem).filter(InventoryItem.tenant_id == tenant_id, InventoryItem.is_active == 1)
    if low_stock:
        q = q.filter(InventoryItem.stock <= InventoryItem.min_stock)
    return q.order_by(InventoryItem.name).all()


@router.patch("/items/{item_id}", response_model=InventoryItemRead)
def update_item(item_id: int, payload: InventoryItemUpdate, request: Request, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("inventory:write"))):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id, InventoryItem.tenant_id == tenant_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ítem no encontrado")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    write_audit(db, user=user, action="update", entity="inventory_item", entity_id=item.id, request=request)
    db.commit()
    db.refresh(item)
    return item


@router.post("/movements", response_model=MovementRead, status_code=201)
def create_movement(payload: MovementCreate, request: Request, db: Session = Depends(get_db),
                    tenant_id: int = Depends(get_tenant_id),
                    user: User = Depends(require_permission("inventory:write"))):
    item = db.query(InventoryItem).filter(InventoryItem.id == payload.item_id, InventoryItem.tenant_id == tenant_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ítem no encontrado")
    if payload.movement_type == "entrada":
        item.stock += payload.quantity
    elif payload.movement_type == "salida":
        if item.stock < payload.quantity:
            raise HTTPException(status_code=400, detail="Stock insuficiente")
        item.stock -= payload.quantity
    elif payload.movement_type == "ajuste":
        item.stock = payload.quantity
    else:
        raise HTTPException(status_code=400, detail="Tipo de movimiento inválido (entrada/salida/ajuste)")

    movement = InventoryMovement(tenant_id=tenant_id, created_by=user.id, **payload.model_dump())
    db.add(movement)
    write_audit(db, user=user, action="create", entity="inventory_movement", entity_id=item.id,
                request=request, details={"type": payload.movement_type, "qty": payload.quantity})
    db.commit()
    db.refresh(movement)
    return movement


@router.get("/movements", response_model=list[MovementRead])
def list_movements(limit: int = 200, db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("inventory:read"))):
    return (db.query(InventoryMovement)
            .filter(InventoryMovement.tenant_id == tenant_id)
            .order_by(InventoryMovement.created_at.desc()).limit(limit).all())
