from decimal import Decimal

from app.parser import TwentyOneVekPriceParser


HTML = """
<html>
  <body>
    <h1>Стирально-сушильная машина Centek CT-1947</h1>

    <script type="application/ld+json">
    {
      "@type": "Product",
      "name": "Стирально-сушильная машина Centek CT-1947",
      "offers": {
        "price": "2158.00",
        "priceCurrency": "BYN"
      }
    }
    </script>

    <div class="product-price__current">2 158,00 Ҕ</div>
    <div class="product-price__old">2 400,00 Ҕ</div>
  </body>
</html>
"""


def test_parses_json_ld_price():
    parser = TwentyOneVekPriceParser(
        "https://www.21vek.by/washing_machines/ct1947_centek_9194252.html"
    )

    assert parser.parse_price(HTML) == Decimal("2158.00")
    assert parser.parse_product_name(HTML).startswith(
        "Стирально-сушильная машина"
    )
    assert parser.parse_currency(HTML) == "BYN"


def test_parses_main_price_without_json_ld():
    html = HTML.replace(
        '<script type="application/ld+json">',
        "<script type='application/ld+json-disabled'>"
    ).replace(
        "</script>",
        "</script>",
        1,
    )

    parser = TwentyOneVekPriceParser(
        "https://www.21vek.by/washing_machines/ct1947_centek_9194252.html"
    )

    assert parser.parse_price(html) == Decimal("2158.00")