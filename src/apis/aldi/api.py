import json
import logging

import requests

from src.apis.base import BaseApi
from src.apis.types import Product
from src.apis.aldi import constants as c

logger = logging.getLogger(__name__)

class AldiApi(BaseApi):
    BASE_URL = "https://www.aldi.pt"

    ALGOLIA_APP_ID = "EO5090GA91"
    ALGOLIA_API_KEY = "9f64a1d0486c96614cfd32552ea3f29d"
    ALGOLIA_AGENT = "Algolia for JavaScript (4.14.2); Browser; JS Helper (3.11.1); react (18.2.0); react-instantsearch (6.33.0)"

    HEADERS = {
        "x-algolia-application-id": ALGOLIA_APP_ID,
        "x-algolia-api-key": ALGOLIA_API_KEY,
        "content-type": "application/x-www-form-urlencoded",
        "Origin": "https://www.aldi.pt",
        "Referer": "https://www.aldi.pt/",
        "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:148.0) Gecko/20100101 Firefox/148.0",
    }

    def get_products_by_name(self, query: str) -> list[Product]:
        logger.info("Searching products by name: %r", query)
        return self._fetch_products({"query": query})

    def get_products_by_brand(self, brand: str, query: str) -> list[Product]:
        logger.info("Searching products by brand: brand=%r query=%r", brand, query)
        return self._fetch_products({"query": f"{brand} {query}"})

    def get_product_details(self, product_id: str) -> Product:
        raise NotImplementedError

    def _fetch_products(self, params: dict) -> list[Product]:
        logger.debug("GET %s params=%s", self.BASE_URL, params)
        url = f"https://{self.ALGOLIA_APP_ID.lower()}-dsn.algolia.net/1/indexes/*/queries"
        payload = json.dumps({
            "requests": [
                {"indexName": "prod_pt_pt_offers",     "query": params.get("query"), "hitsPerPage": 20},
                {"indexName": "prod_pt_pt_assortment", "query": params.get("query"), "hitsPerPage": 20},
            ]
        })
        r = requests.post(url, data=payload, headers=self.HEADERS, params={"x-algolia-agent": self.ALGOLIA_AGENT})
        r.raise_for_status()
        results = r.json()["results"]
        return [self._parse_product(p) for h in results for p in h.get("hits", [])]
    
    def _parse_product(self, hit) -> Product:
        return Product(
            name=       hit.get("productName", "").strip(),
            brand=      hit.get("brandName", ""),
            price=      hit.get("salesPrice"),
            unit_price= hit.get("basePriceFormatted", ""),
            url=        hit.get("productUrl", "")
        )