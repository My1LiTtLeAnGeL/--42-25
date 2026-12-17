"""Тесты на примеры конфигураций из разных предметных областей."""
import tomllib
from pathlib import Path

import pytest

from confconv.cli import convert

EXAMPLES = Path(__file__).parent.parent / "examples"
NAMES = ["web_server", "game", "weather_station"]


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
    assert result["server"]["port"] == 8080
    assert result["server"]["workers"] == 8
    assert result["limits"]["max_body_kb"] == 16384
    assert result["limits"]["timeout_sec"] == 30


def test_game_values():
    """Выборочная проверка вычислений в игровом примере."""
    result, _ = load("game")
    assert result["player"]["hp"] == 200
    assert result["player"]["gold"] == 25
    assert result["levels"][2] == {"id": 3, "enemies": 25}


def test_weather_values():
    """Выборочная проверка вычислений в примере метеостанции."""
    result, _ = load("weather_station")
    assert result["station"]["sensors_total"] == 20
    assert result["thresholds"]["temperature"]["unit"] == "°C"
