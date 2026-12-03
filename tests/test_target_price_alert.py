from decimal import Decimal
from unittest.mock import AsyncMock, patch

from app.parser import check_target_price


class FakeProduct:
    def __init__(self):
        self.id = 1
        self.product_name = "Test product"
        self.product_url = "https://example.com/item"
        self.target_price = Decimal("100.00")


class FakeAlert:
    def __init__(self):
        self.id = 1
        self.telegram_chat_id = "12345"
        self.is_active = True
        self.target_reached_at = None


class FakeDB:
    def __init__(self, alerts):
        self.alerts = alerts

    def query(self, model):
        return self

    def filter(self, *args, **kwargs):
        return self

    def all(self):
        return self.alerts

    def commit(self):
        pass


def test_target_alert_sent_when_price_reaches_target():
    product = FakeProduct()
    alert = FakeAlert()
    db = FakeDB([alert])

    with patch(
        "app.parser.send_target_reached_alert",
        new=AsyncMock(),
    ) as mock_send:
        check_target_price(
            db=db,
            product=product,
            new_price=Decimal("99.00"),
        )

    mock_send.assert_awaited_once()
    assert alert.target_reached_at is not None


def test_target_alert_not_sent_when_price_above_target():
    product = FakeProduct()
    alert = FakeAlert()
    db = FakeDB([alert])

    with patch(
        "app.parser.send_target_reached_alert",
        new=AsyncMock(),
    ) as mock_send:
        check_target_price(
            db=db,
            product=product,
            new_price=Decimal("120.00"),
        )

    mock_send.assert_not_awaited()
    assert alert.target_reached_at is None