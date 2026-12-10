class OpenWeatherError(Exception):
    """Базовое исключение для всех ошибок клиента OpenWeather."""


class APIKeyError(OpenWeatherError):
    """Вызывается при отсутствии или невалидности API-ключа (HTTP 401)."""


class CityNotFoundError(OpenWeatherError):
    """Вызывается, если указанный город не найден (HTTP 404)."""


class APIRequestError(OpenWeatherError):
    """Вызывается при сетевых ошибках или непредвиденных ответах API."""