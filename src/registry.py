from src.apis.aldi.api import AldiApi
from src.apis.continente.api import ContinenteApi
from src.apis.pingodoce.api import PingodoceApi

_apis = {
    "continente": ContinenteApi(),
    "pingodoce": PingodoceApi(),
    "aldi": AldiApi(),
}


def get_api(name: str):
    if name not in _apis:
        raise ValueError(f"Unknown service: {name}. Available: {', '.join(_apis)}")
    return _apis[name]
