import re
import statistics
import time
from pathlib import Path
from urllib.parse import urlencode

from bs4 import BeautifulSoup
from curl_cffi import requests as curl_requests

BASE_URL = "https://www.ebay.com/sch/i.html"
PRICE_RE = re.compile(r"[\d.,]+")
HEADERS = {"Accept-Language": "en-US,en;q=0.9"}

_CUSTOM_CA_BUNDLE = Path(__file__).resolve().parent.parent.parent / "combined_ca_bundle.pem"
VERIFY = str(_CUSTOM_CA_BUNDLE) if _CUSTOM_CA_BUNDLE.exists() else True


def build_sold_listings_url(query: str) -> str:
    params = {"_nkw": query, "LH_Sold": "1", "LH_Complete": "1"}
    return f"{BASE_URL}?{urlencode(params)}"


def _parse_price(text: str) -> float | None:
    match = PRICE_RE.search(text.replace(",", ""))
    if not match:
        return None
    try:
        return float(match.group())
    except ValueError:
        return None


def _fetch_html(url: str) -> str:
    """eBay bloquea peticiones sin sesión previa (403/error page). Visitar la
    home primero para obtener cookies válidas evita el bloqueo anti-bot."""
    session = curl_requests.Session(impersonate="chrome124")
    session.get("https://www.ebay.com/", headers=HEADERS, verify=VERIFY)
    time.sleep(2)
    response = session.get(
        url, headers={**HEADERS, "Referer": "https://www.ebay.com/"}, verify=VERIFY
    )
    response.raise_for_status()
    return response.text


def fetch_sold_prices(query: str, limit: int = 20) -> dict:
    url = build_sold_listings_url(query)

    try:
        html = _fetch_html(url)
    except Exception as exc:
        return {
            "minimo": None,
            "maximo": None,
            "mediana": None,
            "ventas_analizadas": 0,
            "error": f"No se pudo cargar eBay: {exc}",
        }

    soup = BeautifulSoup(html, "html.parser")
    items = soup.select("li.s-card")

    prices = []
    for item in items[:limit]:
        title_el = item.select_one(".s-card__title")
        if title_el and title_el.get_text().strip() == "Shop on eBay":
            continue
        price_el = item.select_one(".s-card__price")
        if not price_el:
            continue
        price = _parse_price(price_el.get_text())
        if price is not None:
            prices.append(price)

    if not prices:
        return {
            "minimo": None,
            "maximo": None,
            "mediana": None,
            "ventas_analizadas": 0,
            "error": "No se encontraron ventas completadas para esta búsqueda",
        }

    return {
        "minimo": min(prices),
        "maximo": max(prices),
        "mediana": statistics.median(prices),
        "ventas_analizadas": len(prices),
        "error": None,
    }
