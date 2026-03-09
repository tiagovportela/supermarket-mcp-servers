import logging
from typing import Literal

from mcp.server.fastmcp import FastMCP

from src.registry import get_api

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

mcp = FastMCP("supermarket-mcp-server", host="127.0.0.1", port=8080)


@mcp.tool()
def search_products(query: str, store: Literal["continente", "aldi"] = "continente") -> str:
    """Search for products by name in a Portuguese supermarket.

    Args:
        query: The product name to search for (e.g. "banana", "leite")
        store: The supermarket to search in. Available stores: "continente", "aldi"
    Returns:
        A formatted string with the search results 
        in form of a list of products, each with its name, price, unit price, and URL.
        or a message if no products were found.
    """
    logger.info("search_products called: query=%r store=%r", query, store)
    try:
        api = get_api(store)
        products = api.get_products_by_name(query)
    except Exception:
        logger.exception("Error in search_products")
        raise
    logger.info("search_products returned %d products", len(products))
    if not products:
        return f"No products found for '{query}' in {store}."
    lines = []
    for p in products:
        lines.append(f"- {p.name}: {p.price} ({p.unit_price}) - {p.url}")
    return "\n".join(lines)

@mcp.tool()
def search_products_by_brand(brand: str, query: str, store: Literal["continente", "pingodoce", "aldi"] = "continente") -> str:
    """Search for products by brand and name in a Portuguese supermarket.

    Args:
        brand: The brand name to search for (e.g. "Agros", "Nestlé")
        query: The product name to search for (e.g. "banana", "leite")
        store: The supermarket to search in. Available stores: "continente", "pingodoce", "aldi"
    Returns:
        A formatted string with the search results 
        in form of a list of products, each with its name, price, unit price, and URL.
        or a message if no products were found.
    """
    logger.info("search_products_by_brand called: brand=%r query=%r store=%r", brand, query, store)
    try:
        api = get_api(store)
        products = api.get_products_by_brand(brand, query)
    except Exception:
        logger.exception("Error in search_products_by_brand")
        raise
    logger.info("search_products_by_brand returned %d products", len(products))
    if not products:
        return f"No products found for '{query}' by '{brand}' in {store}."
    lines = []
    for p in products:
        lines.append(f"- {p.name}: {p.price} ({p.unit_price}) - {p.url}")
    return "\n".join(lines)


@mcp.resource("stores://list")
def list_stores() -> str:
    """List all available supermarkets and their capabilities."""
    return """Available supermarkets:

- continente
  URL: https://www.continente.pt
  Supports: search by name, search by brand

- aldi
  URL: https://www.aldi.pt
  Supports: search by name, search by brand

- pingodoce
  URL: https://www.pingodoce.pt
  Supports: search by brand only
"""


@mcp.prompt(description="Compare prices for a product across all available stores")
def compare_prices(product: str) -> list[dict]:
    return [{"role": "user", "content": (
        f"Search for '{product}' in continente and aldi using the search_products tool. "
        "Compare the prices and recommend the best value option, noting any relevant differences "
        "in quantity or unit price."
    )}]


@mcp.prompt(description="Find the cheapest store for each item in a shopping list")
def build_shopping_list(items: str) -> list[dict]:
    return [{"role": "user", "content": (
        f"I have a shopping list: {items}\n\n"
        "For each item, use the search_products tool to search in both continente and aldi. "
        "Then recommend which store to buy each item from based on price, and give a final "
        "summary of where to shop to minimise total cost."
    )}]


@mcp.prompt(description="Find cheaper alternatives to a branded product")
def find_brand_alternatives(brand: str, product: str, store: str = "continente") -> list[dict]:
    return [{"role": "user", "content": (
        f"In {store}, first search for '{brand} {product}' using search_products_by_brand, "
        f"then search for just '{product}' using search_products. "
        "List any cheaper alternatives to the brand, highlighting price differences and unit prices."
    )}]


def main():
    logger.info("Starting supermarket-mcp-server on http://127.0.0.1:8080/mcp")
    try:
        mcp.run(transport="streamable-http")
    except Exception:
        logger.exception("Server crashed")
        raise


if __name__ == "__main__":
    main()
