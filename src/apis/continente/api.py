import logging

import requests
from bs4 import BeautifulSoup

from src.apis.base import BaseApi
from src.apis.types import Product
from src.apis.continente import constants as c

logger = logging.getLogger(__name__)


class ContinenteApi(BaseApi):
    BASE_URL = "https://www.continente.pt/pesquisa/"
    PAGE_SIZE = 35

    def get_products_by_name(self, query: str) -> list[Product]:
        logger.info("Searching products by name: %r", query)
        return self._paginate({"q": query})

    def get_products_by_brand(self, brand: str, query: str) -> list[Product]:
        logger.info("Searching products by brand: brand=%r query=%r", brand, query)
        return self._paginate({"q": query, "prefn1": "brand", "prefv1": brand})

    def get_product_details(self, product_id: str) -> Product:
        raise NotImplementedError

    def _paginate(self, params: dict) -> list[Product]:
        first_page = self._fetch_page(params, start=0)
        #counter = first_page.find("div", class_=c.NUMBER_OF_PRODUCTS_CLASS)
        #if not counter:
        #    logger.warning("Product counter not found, assuming single page of results")
        #    total = self.PAGE_SIZE
        #else:
        #    total = int(counter.text.strip().split()[2])
        #    logger.info("Total products found: %d", total)
        total = self.PAGE_SIZE
        products = self._extract_products(first_page)
        for start in range(self.PAGE_SIZE, total, self.PAGE_SIZE):
            logger.debug("Fetching page at start=%d", start)
            products += self._extract_products(self._fetch_page(params, start))
        logger.info("Pagination complete, returning %d products", len(products))
        return products

    def _fetch_page(self, params: dict, start: int) -> BeautifulSoup:
        url = self.BASE_URL
        full_params = {**params, "start": start, "sz": self.PAGE_SIZE}
        logger.debug("GET %s params=%s", url, full_params)
        response = requests.get(url, params=full_params)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")

    def _extract_products(self, soup: BeautifulSoup) -> list[Product]:
        products = []
        skipped = 0
        for tile in soup.find_all("div", class_=c.PRODUCTS_CLASS):
            try:
                info = tile.find("div", class_=c.INFO_CARD_CLASS)
                products.append(Product(
                    name=info.find("h2", class_=c.NAME_CLASS).text.strip(),
                    brand="",
                    price=info.find("span", class_=c.PRICE_CLASS).text.strip(),
                    unit_price=info.find("div", class_=c.UNIT_PRICE_CLASS).text.strip(),
                    url=info.find("div", class_=c.URL_CLASS).find("a")["href"],
                ))
            except (AttributeError, TypeError, KeyError):
                skipped += 1
                continue
        if skipped:
            logger.warning("Skipped %d malformed product tiles", skipped)
        return products

if __name__ == "__main__":
    api = ContinenteApi()
    products = api.get_products_by_name("banana")
    for p in products:
        print(f"{p.name}: {p.price} ({p.unit_price}) - {p.url}")
    print(f"Found {len(products)} products.")
    #products = api.get_products_by_brand("Agros", "banana")
    #for p in products:
    #    print(f"{p.name}: {p.price} ({p.unit_price}) - {p.url}")
    #print(f"Found {len(products)} products.")
    
