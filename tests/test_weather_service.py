import unittest
from unittest.mock import Mock, patch

import requests

from services.weather_service import get_weather


class WeatherServiceTests(unittest.TestCase):
    def test_empty_city(self):
        self.assertIn("Enter a city", get_weather("  "))

    @patch("services.weather_service.requests.get")
    def test_city_not_found(self, mock_get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"results": []}
        mock_get.return_value = response

        result = get_weather("Unknown City")

        self.assertIn("Could not find", result)

    @patch("services.weather_service.requests.get")
    def test_successful_weather_query(self, mock_get):
        geo_response = Mock()
        geo_response.raise_for_status.return_value = None
        geo_response.json.return_value = {
            "results": [{"name": "São Paulo", "admin1": "São Paulo", "latitude": -23.55, "longitude": -46.63}]
        }

        weather_response = Mock()
        weather_response.raise_for_status.return_value = None
        weather_response.json.return_value = {
            "current": {
                "temperature_2m": 25.4,
                "apparent_temperature": 26.1,
                "relative_humidity_2m": 78,
                "precipitation": 1.2,
                "rain": 1.2,
                "weather_code": 63,
                "cloud_cover": 86,
                "wind_speed_10m": 12.3,
                "wind_direction_10m": 180,
                "wind_gusts_10m": 20.5,
            }
        }

        mock_get.side_effect = [geo_response, weather_response]

        result = get_weather("São Paulo")

        self.assertIn("25.4°C", result)
        self.assertIn("Moderate rain", result)
        self.assertIn("humidity 78%", result)
        self.assertIn("rain 1.2 mm", result)
        self.assertIn("12.3 km/h", result)

    @patch("services.weather_service.requests.get")
    def test_network_error(self, mock_get):
        mock_get.side_effect = requests.Timeout("timeout")

        result = get_weather("Recife")

        self.assertIn("Error while contacting", result)


if __name__ == "__main__":
    unittest.main()
