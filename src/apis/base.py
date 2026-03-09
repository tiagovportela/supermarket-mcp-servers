from src.apis.types import Product

class BaseApi:
    BASE_URL: str = ""
    def get_products_by_name(self,query: str) -> list[Product]:
        raise NotImplementedError("This method should be implemented by subclasses")
    
    def get_products_by_brand(self, brand: str, query: str) -> list[Product]:
        raise NotImplementedError("This method should be implemented by subclasses")


    def get_product_details(self, product_id: str) -> Product:
        raise NotImplementedError("This method should be implemented by subclasses")