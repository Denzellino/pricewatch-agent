from decimal import Decimal

import pytest

from app.parser import GenericPriceParser


@pytest.mark.parametrize(
    ("raw_price", "expected"),
    [
        ("2.54", Decimal("2.54")),
        ("2,54", Decimal("2.54")),
        ("1 234,56", Decimal("1234.56")),
        ("1,234.56", Decimal("1234.56")),
        ("1 234.56", Decimal("1234.56")),
        ("BYN 2.54", Decimal("2.54")),
        ("2.54 BYN", Decimal("2.54")),
        ("$1,234.56", Decimal("1234.56")),
        ("1 234 567,89", Decimal("1234567.89")),
    ],
)
def test_clean_price_formats(raw_price, expected):
    parser = GenericPriceParser("https://example.com/product")

    assert parser._clean_price(raw_price) == expected


@pytest.mark.parametrize(
    "raw_price",
    ["", "нет цены", "0", "-10", "abc123"],
)
def test_clean_price_rejects_invalid_values(raw_price):
    parser = GenericPriceParser("https://example.com/product")

    assert parser._clean_price(raw_price) is None


def test_parse_price_from_html():
    html = """
    <html>
        <body>
            <h1>Кабель ВВГ</h1>
            <div class="product-price">1 234,56 руб.</div>
        </body>
    </html>
    """

    parser = GenericPriceParser("https://example.com/product")

    assert parser.parse_price(html) == Decimal("1234.56")
    assert parser.parse_product_name(html) == "Кабель ВВГ"