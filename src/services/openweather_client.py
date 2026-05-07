from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

from src.config import API_BASE_URL, DEFAULT_LANGUAGE, DEFAULT_UNITS, OPENWEATHER_API_KEY


class WeatherAPIError(RuntimeError):
    pass


@dataclass(slots=True)
class OpenWeatherClient:
    api_key: str = OPENWEATHER_API_KEY
    base_url: str = API_BASE_URL
    units: str = DEFAULT_UNITS
    language: str = DEFAULT_LANGUAGE
    timeout: int = 12

    def _request(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise WeatherAPIError("OpenWeather API key is missing")

        payload = dict(params)
        payload["appid"] = self.api_key
        payload["units"] = self.units
        payload["lang"] = self.language
        url = f"{self.base_url}/{endpoint.lstrip('/') }"

        try:
            response = requests.get(url, params=payload, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as exc:
            message = "OpenWeather request failed"
            try:
                details = response.json().get("message", "")
                if details:
                    message = f"{message}: {details}"
            except Exception:
                pass
            raise WeatherAPIError(message) from exc
        except requests.RequestException as exc:
            raise WeatherAPIError(f"Failed to connect to OpenWeather: {exc}") from exc

    def fetch_current_weather(self, city: str) -> dict[str, Any]:
        return self._request("weather", {"q": city})

    def fetch_forecast(self, city: str) -> dict[str, Any]:
        return self._request("forecast", {"q": city})
