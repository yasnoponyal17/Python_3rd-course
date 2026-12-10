from typing import Any, Dict
import requests

from .exceptions import APIKeyError, APIRequestError, CityNotFoundError


class OpenWeatherClient:
    """Клиент для получения данных о погоде через OpenWeatherMap API."""

    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    def __init__(
        self,
        api_key: str,
        units: str = "metric",
        lang: str = "ru",
        timeout: int = 10,
    ) -> None:
        """
        Инициализирует клиент OpenWeather.

        :param api_key: Ключ доступа к OpenWeatherMap API.
        :param units: Единицы измерения ('metric', 'imperial', 'standard').
        :param lang: Язык описания погоды (например, 'ru', 'en').
        :param timeout: Таймаут HTTP-запроса в секундах.
        """
        if not api_key or not api_key.strip():
            raise APIKeyError("API-ключ не может быть пустым.")

        self.api_key = api_key.strip()
        self.units = units
        self.lang = lang
        self.timeout = timeout

    def _make_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Выполняет HTTP-запрос к API и обрабатывает возможные ошибки."""
        request_params = {
            **params,
            "appid": self.api_key,
            "units": self.units,
            "lang": self.lang,
        }

        try:
            response = requests.get(
                self.BASE_URL,
                params=request_params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise APIRequestError(f"Ошибка сети при запросе к OpenWeather: {exc}") from exc

        if response.status_code == 401:
            raise APIKeyError("Неверный или неактивный API-ключ.")
        if response.status_code == 404:
            raise CityNotFoundError("Указанный город или локация не найдены.")
        if not response.ok:
            raise APIRequestError(
                f"Ошибка API OpenWeather (HTTP {response.status_code}): {response.text}"
            )

        return response.json()

    def get_current_weather(self, city: str) -> Dict[str, Any]:
        """
        Возвращает текущую погоду по названию города.

        :param city: Название города (например, 'Saint Petersburg' или 'Москва').
        :return: Словарь с данными о погоде из ответа API.
        """
        if not city or not city.strip():
            raise ValueError("Название города не может быть пустым.")
        return self._make_request({"q": city.strip()})

    def get_weather_by_coords(self, lat: float, lon: float) -> Dict[str, Any]:
        """
        Возвращает текущую погоду по географическим координатам.

        :param lat: Широта.
        :param lon: Долгота.
        :return: Словарь с данными о погоде из ответа API.
        """
        return self._make_request({"lat": lat, "lon": lon})