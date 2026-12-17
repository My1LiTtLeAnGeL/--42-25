"""Тесты на примеры конфигураций из разных предметных областей."""
import tomllib
from pathlib import Path

import pytest

from confconv.cli import convert

EXAMPLES = Path(__file__).parent.parent / "examples"
NAMES = ["web_server", "game", "weather_station"]
WEB_PORT = 8080
WEB_WORKERS = 8
WEB_MAX_BODY_KB = 16384
WEB_TIMEOUT = 30
PLAYER_HP = 200
PLAYER_GOLD = 25
SENSORS_TOTAL = 20


def load(name):
    """Читает пример и возвращает (результат, эталон) как словари."""
    source = (EXAMPLES / f"{name}.conf").read_text(encoding="utf-8")
    expected = (EXAMPLES / f"{name}.toml").read_text(encoding="utf-8")
    return tomllib.loads(convert(source)), tomllib.loads(expected)


@pytest.mark.parametrize("name", NAMES)
def test_example_matches_expected(name):
    """Результат конвертации совпадает с эталонным TOML."""
    result, expected = load(name)
    assert result == expected


def test_web_server_values():
    """Выборочная проверка вычислений в примере веб-сервера."""
    result, _ = load("web_server")
    assert result["server"]["port"] == WEB_PORT
    assert result["server"]["workers"] == WEB_WORKERS
    assert result["limits"]["max_body_kb"] == WEB_MAX_BODY_KB
    assert result["limits"]["timeout_sec"] == WEB_TIMEOUT


def test_game_values():
    """Выборочная проверка вычислений в игровом примере."""
    result, _ = load("game")
    assert result["player"]["hp"] == PLAYER_HP
    assert result["player"]["gold"] == PLAYER_GOLD
    assert result["levels"][2] == {"id": 3, "enemies": 25}


def test_weather_values():
    """Выборочная проверка вычислений в примере метеостанции."""
    result, _ = load("weather_station")
    assert result["station"]["sensors_total"] == SENSORS_TOTAL
    assert result["thresholds"]["temperature"]["unit"] == "°C"
