"""
Web search and scraping tools for the Canadian deals agent.

Provides functions that are exposed as Claude tools so the agent can
fetch and parse retailer pages to find product deals.
"""

from __future__ import annotations

import re
from urllib.parse import quote_plus

import httpx
from bs4 import BeautifulSoup

from retailers.canadian_retailers import RETAILERS, get_retailers_for_category

# Shared HTTP client settings
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-CA,en;q=0.9",
}
_TIMEOUT = 20.0


def _build_search_url(retailer: dict, query: str) -> str:
    """Build the search URL for a retailer given a query string."""
    return retailer["search_url"].format(query=quote_plus(query))


def _extract_text_content(html: str, max_chars: int = 12000) -> str:
    """Strip HTML to readable text, truncated to *max_chars*."""
    soup = BeautifulSoup(html, "lxml")

    # Remove scripts, styles, navs, footers — noise for deal extraction
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "svg"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    # Collapse excessive whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text[:max_chars]


def _extract_price_snippets(html: str, max_items: int = 15) -> list[dict]:
    """
    Best-effort extraction of product names and prices from raw HTML.

    Returns a list of dicts with keys: name, price, sale_price (optional), url (optional).
    This uses common patterns found across many retailer sites.
    """
    soup = BeautifulSoup(html, "lxml")
    results: list[dict] = []

    # Strategy 1: Look for price patterns in structured product cards
    price_pattern = re.compile(r"\$\s?\d[\d,]*\.?\d{0,2}")

    # Common product container selectors across retailer sites
    product_selectors = [
        "[data-testid*='product']",
        "[class*='product-card']",
        "[class*='product-item']",
        "[class*='ProductCard']",
        "[class*='search-result']",
        "[class*='item-card']",
        ".product",
        ".product-tile",
        "article",
    ]

    for selector in product_selectors:
        cards = soup.select(selector)
        if not cards:
            continue
        for card in cards[:max_items]:
            text = card.get_text(separator=" ", strip=True)
            prices = price_pattern.findall(text)
            if not prices:
                continue

            # Try to find a product name from headings or links
            name_el = card.select_one("h2, h3, h4, a[class*='name'], a[class*='title'], [class*='name'], [class*='title']")
            name = name_el.get_text(strip=True) if name_el else text[:100]

            link_el = card.select_one("a[href]")
            url = link_el["href"] if link_el else None

            entry: dict = {"name": name, "price": prices[0]}
            if len(prices) > 1:
                entry["original_price"] = prices[0]
                entry["sale_price"] = prices[1]
            if url:
                entry["url"] = url
            results.append(entry)

        if results:
            break  # stop after first selector that yields results

    # Strategy 2: Fallback — scan the whole page for price-adjacent text
    if not results:
        all_text = soup.get_text(separator="\n", strip=True)
        for match in price_pattern.finditer(all_text):
            start = max(0, match.start() - 120)
            end = min(len(all_text), match.end() + 40)
            snippet = all_text[start:end].replace("\n", " ").strip()
            results.append({"snippet": snippet, "price": match.group()})
            if len(results) >= max_items:
                break

    return results


# ---------------------------------------------------------------------------
# Public tool functions (called by the Claude agent via tool_use)
# ---------------------------------------------------------------------------

def search_retailer(retailer_name: str, query: str) -> dict:
    """
    Search a specific Canadian retailer for a product.

    Args:
        retailer_name: Name of the retailer (e.g. "Amazon.ca", "Best Buy Canada").
        query: Product search terms.

    Returns:
        A dict with retailer info, the search URL, and extracted product/price data.
    """
    retailer = None
    name_lower = retailer_name.lower()
    for r in RETAILERS:
        if name_lower in r["name"].lower() or r["name"].lower() in name_lower:
            retailer = r
            break

    if retailer is None:
        return {"error": f"Retailer '{retailer_name}' not found. Available: {[r['name'] for r in RETAILERS]}"}

    url = _build_search_url(retailer, query)

    try:
        with httpx.Client(headers=_HEADERS, timeout=_TIMEOUT, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
    except httpx.HTTPError as exc:
        return {
            "retailer": retailer["name"],
            "search_url": url,
            "error": f"HTTP request failed: {exc}",
        }

    products = _extract_price_snippets(resp.text)
    page_text = _extract_text_content(resp.text)

    return {
        "retailer": retailer["name"],
        "search_url": url,
        "products_found": len(products),
        "products": products,
        "page_text_preview": page_text,
    }


def search_multiple_retailers(query: str, category: str | None = None) -> list[dict]:
    """
    Search across multiple Canadian retailers for a product.

    Args:
        query: Product search terms.
        category: Optional category to narrow down which retailers to search
                  (e.g. "electronics", "home", "sports"). If omitted, searches
                  the top general-purpose retailers.

    Returns:
        A list of result dicts, one per retailer searched.
    """
    if category:
        retailers = get_retailers_for_category(category)
    else:
        # Default: search the largest general retailers
        default_names = ["Amazon.ca", "Walmart Canada", "Best Buy Canada", "Canadian Tire", "Costco Canada"]
        retailers = [r for r in RETAILERS if r["name"] in default_names]

    results = []
    for retailer in retailers:
        url = _build_search_url(retailer, query)
        try:
            with httpx.Client(headers=_HEADERS, timeout=_TIMEOUT, follow_redirects=True) as client:
                resp = client.get(url)
                resp.raise_for_status()
            products = _extract_price_snippets(resp.text)
            page_text = _extract_text_content(resp.text, max_chars=4000)
            results.append({
                "retailer": retailer["name"],
                "search_url": url,
                "products_found": len(products),
                "products": products,
                "page_text_preview": page_text,
            })
        except httpx.HTTPError as exc:
            results.append({
                "retailer": retailer["name"],
                "search_url": url,
                "error": str(exc),
            })

    return results


def fetch_product_page(url: str) -> dict:
    """
    Fetch a specific product page and extract details.

    Args:
        url: Full URL of a product page on any Canadian retailer site.

    Returns:
        A dict with the extracted page text and any prices found.
    """
    try:
        with httpx.Client(headers=_HEADERS, timeout=_TIMEOUT, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
    except httpx.HTTPError as exc:
        return {"url": url, "error": f"HTTP request failed: {exc}"}

    soup = BeautifulSoup(resp.text, "lxml")

    title_el = soup.select_one("h1, [class*='product-title'], [class*='productName']")
    title = title_el.get_text(strip=True) if title_el else None

    price_pattern = re.compile(r"\$\s?\d[\d,]*\.?\d{0,2}")
    prices = price_pattern.findall(soup.get_text())

    page_text = _extract_text_content(resp.text, max_chars=8000)

    return {
        "url": url,
        "title": title,
        "prices_found": prices[:10],
        "page_text_preview": page_text,
    }


def list_retailers(category: str | None = None) -> list[dict]:
    """
    List available Canadian retailers, optionally filtered by category.

    Args:
        category: Optional category filter (e.g. "electronics", "sports").

    Returns:
        List of retailer info dicts.
    """
    if category:
        retailers = get_retailers_for_category(category)
    else:
        retailers = RETAILERS

    return [
        {"name": r["name"], "domain": r["domain"], "categories": r["categories"]}
        for r in retailers
    ]
