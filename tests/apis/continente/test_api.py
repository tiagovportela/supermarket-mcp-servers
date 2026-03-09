import unittest
from unittest.mock import patch, MagicMock

from src.apis.continente.api import ContinenteApi


class TestContinenteApi(unittest.TestCase):
    def setUp(self):
        self.api = ContinenteApi()

    @patch("src.apis.continente.api.requests.get")
    def test_get_products_by_name(self, mock_get):
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.text = """
        <html>
            <body>
                <div class="productTile">
                    <div class="ct-tile-body d-flex flex-column justify-content-between">
                        <div class="ct-pdp-link">
                            <a href="/banana-1"></a>
                        </div>
                        <h2 class="pwc-tile--description"> Banana </h2>
                        <span class="pwc-tile--price-primary"> 1.99€ </span>
                        <div class="pwc-tile--price-secondary"> 1.99€/KG </div>
                    </div>
                </div>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        results = self.api.get_products_by_name("banana")

        mock_get.assert_called_once_with(
            "https://www.continente.pt/pesquisa/",
            params={"q": "banana"},
        )
        self.assertEqual(len(results), 1)
        product = results[0]
        self.assertEqual(product.name, "Banana")
        self.assertEqual(product.price, "1.99€")
        self.assertEqual(product.unit_price, "1.99€/KG")
        self.assertEqual(product.url, "/banana-1")

    @patch("src.apis.continente.api.requests.get")
    def test_get_products_by_name_empty(self, mock_get):
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.text = "<html><body></body></html>"
        mock_get.return_value = mock_response

        results = self.api.get_products_by_name("nonexistent")

        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()
