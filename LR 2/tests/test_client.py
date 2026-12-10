from unittest.mock import Mock, patch
import pytest
import requests

from openweather_efimov import (
    APIKeyError,
    APIRequestError,
    CityNotFoundError,
    OpenWeatherClient,
)


def test_init_empty_api_key_raises_error():
    with pytest.raises(APIKeyError):
        OpenWeatherClient(api_key="   ")


def test_get_current_weather_empty_city_raises_error():
    client = OpenWeatherClient(api_key="test_key")
    with pytest.raises(ValueError):
        client.get_current_weather("")


@patch("openweather_efimov.client.requests.get")
def test_get_current_weather_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.ok = True
    mock_response.json.return_value = {
        "name": "Moscow",
        "main": {"temp": 15.5},
        "weather": [{"description": "ясно"}],
    }
    mock_get.return_value = mock_response

    client = OpenWeatherClient(api_key="test_key", units="metric", lang="ru")
    result = client.get_current_weather("Moscow")

    assert result["name"] == "Moscow"
    assert result["main"]["temp"] == 15.5
    mock_get.assert_called_once_with(
        OpenWeatherClient.BASE_URL,
        params={"q": "Moscow", "appid": "test_key", "units": "metric", "lang": "ru"},
        timeout=10,
    )


@patch("openweather_efimov.client.requests.get")
def test_get_weather_by_coords_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.ok = True
    mock_response.json.return_value = {"name": "Saint Petersburg", "main": {"temp": 10.0}}
    mock_get.return_value = mock_response

    client = OpenWeatherClient(api_key="test_key")
    result = client.get_weather_by_coords(lat=59.9343, lon=30.3351)

    assert result["name"] == "Saint Petersburg"
    mock_get.assert_called_once_with(
        OpenWeatherClient.BASE_URL,
        params={
            "lat": 59.9343,
            "lon": 30.3351,
            "appid": "test_key",
            "units": "metric",
            "lang": "ru",
        },
        timeout=10,
    )


@patch("openweather_efimov.client.requests.get")
def test_invalid_api_key_401(mock_get):
    mock_response = Mock()
    mock_response.status_code = 401
    mock_response.ok = False
    mock_get.return_value = mock_response

    client = OpenWeatherClient(api_key="wrong_key")
    with pytest.raises(APIKeyError):
        client.get_current_weather("Moscow")


@patch("openweather_efimov.client.requests.get")
def test_city_not_found_404(mock_get):
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.ok = False
    mock_get.return_value = mock_response

    client = OpenWeatherClient(api_key="test_key")
    with pytest.raises(CityNotFoundError):
        client.get_current_weather("UnknownCity123")


@patch("openweather_efimov.client.requests.get")
def test_network_error_raises_api_request_error(mock_get):
    mock_get.side_effect = requests.ConnectionError("No internet")

    client = OpenWeatherClient(api_key="test_key")
    with pytest.raises(APIRequestError):
        client.get_current_weather("Moscow")