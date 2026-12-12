"""Интеграционные тесты: нужны запущенные Marketplace и Recommendations."""
import asyncio
import json
import os
from urllib.error import HTTPError
from urllib.request import urlopen

import grpc
import pytest
from fastapi import HTTPException
from marketplace import RECOMMENDATIONS_HOST, RECOMMENDATIONS_PORT, fetch_recommendations
from recommendations_pb2_grpc import RecommendationsStub

BASE_URL = os.getenv("MARKETPLACE_URL", "http://localhost:8000")


def test_homepage_renders_books():
    with urlopen(f"{BASE_URL}/?category=science_fiction", timeout=5) as response:
        page = response.read().decode("utf-8")
    assert "<title>Online Books For You</title>" in page
    assert "Science fiction books you may like" in page
    assert page.count("<li>") == 3


def test_api_returns_recommendations():
    url = f"{BASE_URL}/api/v1/recommendations?user_id=1&category=science_fiction&max_results=2"
    with urlopen(url, timeout=5) as response:
        assert response.status == 200
        books = json.load(response)
    assert len(books) == 2
    assert set(books[0]) == {"id", "title"}


def test_api_supports_self_help_and_exclude_ids():
    url = f"{BASE_URL}/api/v1/recommendations?user_id=1&category=self_help&max_results=10&exclude_ids=9"
    with urlopen(url, timeout=5) as response:
        assert response.status == 200
        books = json.load(response)
    returned_ids = {book["id"] for book in books}
    assert returned_ids == {10, 11}


def test_api_returns_422_for_invalid_query():
    url = f"{BASE_URL}/api/v1/recommendations?user_id=1&category=unknown_category&max_results=2"
    with pytest.raises(HTTPError) as exc_info:
        urlopen(url, timeout=5)
    assert exc_info.value.code == 422


# Задание 5: проверка перевода gRPC INVALID_ARGUMENT в HTTP 400
def test_returns_400_on_grpc_invalid_argument():
    async def call_with_invalid_max_results():
        async with grpc.aio.insecure_channel(
            f"{RECOMMENDATIONS_HOST}:{RECOMMENDATIONS_PORT}"
        ) as channel:
            stub = RecommendationsStub(channel)
            await fetch_recommendations(stub, user_id=1, category="mystery", max_results=0)

    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(call_with_invalid_max_results())
    assert exc_info.value.status_code == 400
    assert "max_results" in exc_info.value.detail