from pathlib import Path
from unittest.mock import patch

from ebay_scraper.scraper import _is_noise, _is_relevant, _parse_price, fetch_sold_prices

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ebay_sold_listings.html"


def test_parse_price_basic():
    assert _parse_price("$23.85") == 23.85


def test_parse_price_with_thousands_separator():
    assert _parse_price("$1,234.50") == 1234.50


def test_parse_price_no_number_returns_none():
    assert _parse_price("free shipping") is None


def test_is_noise_detects_lot_keywords():
    assert _is_noise("Job lot of 50 football stickers mixed players")
    assert not _is_noise("Lionel Messi 2026 World Cup Panini Prizm #MX-10")


def test_is_relevant_without_must_contain():
    assert _is_relevant("cualquier cosa", None)


def test_is_relevant_with_must_contain():
    assert _is_relevant("Lionel Messi 2026 World Cup", ["Messi"])
    assert not _is_relevant("Cristiano Ronaldo 2026 World Cup", ["Messi"])


def test_fetch_sold_prices_filters_noise_and_irrelevant():
    html = FIXTURE.read_text()
    with patch("ebay_scraper.scraper._fetch_html", return_value=html):
        result = fetch_sold_prices("messi 2026 panini", must_contain=["Messi"])

    assert result["ventas_analizadas"] == 2
    assert result["minimo"] == 23.85
    assert result["maximo"] == 45.00
    assert result["listings_descartados"] == 2  # lote descartado + Ronaldo irrelevante
    assert result["error"] is None


def test_fetch_sold_prices_handles_fetch_failure():
    with patch("ebay_scraper.scraper._fetch_html", side_effect=Exception("boom")):
        result = fetch_sold_prices("query")

    assert result["ventas_analizadas"] == 0
    assert "No se pudo cargar eBay" in result["error"]
