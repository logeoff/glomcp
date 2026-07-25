import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class WeatherMCPServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_endpoint(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_mcp_tools_list(self) -> None:
        response = self.client.post(
            "/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"]["tools"][0]["name"], "get_current_weather")

    @patch("app.main.fetch_current_weather")
    def test_mcp_weather_tool(self, mock_fetch) -> None:
        mock_fetch.return_value = {
            "city": "London",
            "country": "GB",
            "temperature_c": 20.5,
            "humidity_percent": 55,
            "weather_description": "Clear sky",
            "wind_speed_kph": 12.0,
        }

        response = self.client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "get_current_weather", "arguments": {"city": "London"}},
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("London", response.text)
        self.assertIn("Clear sky", response.text)


if __name__ == "__main__":
    unittest.main()
