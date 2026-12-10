# Лабораторная работа 2. Создание своего пакета. Публикация на pypi.
# openweather-efimov


Лёгкий и типизированный Python-клиент для получения актуальных данных о погоде через [OpenWeatherMap API (v2.5)](https://openweathermap.org/current).

## Возможности

- Получение текущей погоды по названию города или географическим координатам (`lat`, `lon`).
- Настройка единиц измерения (`metric`, `imperial`, `standard`), языка ответа и таймаута запросов.
- Продуманная иерархия исключений для удобной обработки ошибок API и сети.
- Полная поддержка аннотаций типов (`type hints`) и совместимость с Python 3.8+.

## Исходный код

Репозиторий проекта на GitHub:  
[https://github.com/yasnoponyal17/Python_3rd-course/tree/main/LR%202](https://github.com/yasnoponyal17/Python_3rd-course/tree/main/LR%202)

---

## Требования

* Python **3.8** или выше
* Библиотека `requests>=2.25.0` (устанавливается автоматически)
* API-ключ от [OpenWeatherMap](https://home.openweathermap.org/api_keys)

## Установка

Установка пакета из тестового репозитория **TestPyPI**:

```bash
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ openweather-efimov
```

---

## Быстрый старт

### Погода по названию города

```python
from openweather_efimov import OpenWeatherClient

client = OpenWeatherClient(api_key="ВАШ_API_КЛЮЧ", units="metric", lang="ru")
weather = client.get_current_weather("Saint Petersburg")

print(f"Город: {weather['name']}")
print(f"Температура: {weather['main']['temp']}°C")
print(f"Ощущается как: {weather['main']['feels_like']}°C")
print(f"Описание: {weather['weather'][0]['description']}")
```

### Погода по координатам

```python
from openweather_efimov import OpenWeatherClient

client = OpenWeatherClient(api_key="ВАШ_API_КЛЮЧ")
weather = client.get_weather_by_coords(lat=59.9343, lon=30.3351)

print(f"Температура: {weather['main']['temp']}°C")
```

---

## Справочник API

### `OpenWeatherClient(api_key, units="metric", lang="ru", timeout=10)`

| Параметр | Тип | По умолчанию | Описание |
| :--- | :--- | :--- | :--- |
| `api_key` | `str` | — *(обязательный)* | Ключ доступа к OpenWeatherMap API. |
| `units` | `str` | `"metric"` | Единицы измерения: `"metric"` (°C), `"imperial"` (°F) или `"standard"` (K). |
| `lang` | `str` | `"ru"` | Язык текстового описания погоды (например, `"ru"`, `"en"`). |
| `timeout` | `int` | `10` | Максимальное время ожидания ответа от сервера в секундах. |

### Методы клиента

* **`get_current_weather(city: str) -> dict`** - возвращает словарь с данными о текущей погоде по названию города. При пустой строке вызывает `ValueError`.
* **`get_weather_by_coords(lat: float, lon: float) -> dict`** - возвращает словарь с данными о текущей погоде по широте (`lat`) и долготе (`lon`).

---

## Обработка ошибок

Все исключения библиотеки наследуются от базового класса `OpenWeatherError`.

| Исключение | Когда возникает |
| :--- | :--- |
| `OpenWeatherError` | Базовый класс для перехвата любых ошибок библиотеки. |
| `APIKeyError` | Передан пустой, неверный или неактивный API-ключ (HTTP `401`). |
| `CityNotFoundError` | Указанный город или локация не найдены (HTTP `404`). |
| `APIRequestError` | Проблемы с сетью, превышен таймаут или получен неожиданный код ответа сервера. |

**Пример перехвата ошибок:**

```python
from openweather_efimov import (
    OpenWeatherClient,
    APIKeyError,
    CityNotFoundError,
    APIRequestError,
)

client = OpenWeatherClient(api_key="ВАШ_API_КЛЮЧ")

try:
    data = client.get_current_weather("НесуществующийГород")
except CityNotFoundError:
    print("Такой город не найден.")
except APIKeyError:
    print("Проверьте корректность API-ключа.")
except APIRequestError as err:
    print(f"Сетевая ошибка или сбой API: {err}")
```

---

## Разработка и тестирование

Для локальной установки пакета в режиме разработки вместе с инструментами тестирования:

```bash
pip install -e ".[dev]"
```

Запуск юнит-тестов:

```bash
pytest
```

## Лицензия

Проект распространяется под лицензией MIT. Полный текст доступен в файле [LICENSE](https://github.com/yasnoponyal17/Python_3rd-course/blob/main/LR%202/LICENSE).