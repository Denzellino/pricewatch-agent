from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, Product, User
from app.parser import send_price_alert
from app.utils.auth import get_current_active_user

router = APIRouter(prefix="/products", tags=["alerts"])


class AlertCreate(BaseModel):
    telegram_chat_id: str
    threshold_percent: float = 10.0

    @field_validator("telegram_chat_id")
    @classmethod
    def validate_chat_id(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Telegram chat ID is required")

        return value

    @field_validator("threshold_percent")
    @classmethod
    def validate_threshold(cls, value: float) -> float:
        if not 0 < value <= 100:
            raise ValueError("Threshold must be between 0 and 100")

        return value


class AlertResponse(BaseModel):
    id: int
    product_id: int
    telegram_chat_id: str
    threshold_percent: float
    is_active: bool
    last_sent_at: object | None = None

    class Config:
        from_attributes = True


def _get_owned_product(
    db: Session,
    product_id: int,
    current_user: User,
) -> Product:
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.user_id == current_user.id,
    ).first()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return product


@router.get("/{product_id}/alerts", response_model=list[AlertResponse])
def get_alerts(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _get_owned_product(db, product_id, current_user)

    return db.query(Alert).filter(
        Alert.product_id == product_id,
    ).all()


@router.post("/{product_id}/alerts", response_model=AlertResponse)
def create_alert(
    product_id: int,
    alert_data: AlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    product = _get_owned_product(db, product_id, current_user)

    existing = db.query(Alert).filter(
        Alert.product_id == product_id,
        Alert.telegram_chat_id == alert_data.telegram_chat_id,
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alert already exists for this chat",
        )

    alert = Alert(
        product_id=product.id,
        telegram_chat_id=alert_data.telegram_chat_id,
        threshold_percent=Decimal(str(alert_data.threshold_percent)),
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


@router.patch("/{product_id}/alerts/{alert_id}", response_model=AlertResponse)
def update_alert(
    product_id: int,
    alert_id: int,
    alert_data: AlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _get_owned_product(db, product_id, current_user)

    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.product_id == product_id,
    ).first()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    alert.telegram_chat_id = alert_data.telegram_chat_id
    alert.threshold_percent = Decimal(str(alert_data.threshold_percent))

    db.commit()
    db.refresh(alert)

    return alert


@router.post("/{product_id}/alerts/{alert_id}/toggle")
def toggle_alert(
    product_id: int,
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _get_owned_product(db, product_id, current_user)

    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.product_id == product_id,
    ).first()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    alert.is_active = not alert.is_active
    db.commit()

    return {"status": "success", "is_active": alert.is_active}


@router.post("/{product_id}/alerts/{alert_id}/test")
async def send_test_alert(
    product_id: int,
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    product = _get_owned_product(db, product_id, current_user)

    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.product_id == product_id,
    ).first()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    if product.current_price is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product price is not available yet",
        )

    try:
        await send_price_alert(
            chat_id=alert.telegram_chat_id,
            product_name=product.product_name,
            old_price=float(product.current_price),
            new_price=float(product.current_price),
            product_url=product.product_url,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to send Telegram notification",
        ) from exc

    return {"status": "success"}

@router.delete("/{product_id}/alerts/{alert_id}")
def delete_alert(
    product_id: int,
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _get_owned_product(db, product_id, current_user)

    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.product_id == product_id,
    ).first()

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found",
        )

    db.delete(alert)
    db.commit()

    return {"status": "success", "deleted_alert_id": alert_id}