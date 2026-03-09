from dataclasses import dataclass


@dataclass
class Product:
    name: str
    brand: str
    price: str
    unit_price: str
    url: str
    
    