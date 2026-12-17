"""Тесты записи TOML."""
import tomllib

import pytest

from confconv.toml_writer import dump_toml, format_inline, quote_string


@pytest.mark.parametrize("text, expected", [
    ("abc", '"abc"'),
    ("", '""'),
    ('say "hi"', '"say \\"hi\\""'),
    ("a\\b", '"a\\\\b"'),
    ("a\nb", '"a\\nb"'),
    ("a\tb", '"a\\tb"'),
    ("Привет", '"Привет"'),
    ("a\x00b", '"a\\U00000000b"'),
])
def test_quote_string(text, expected):
    """Строки экранируются по правилам TOML."""
    assert quote_string(text) == expected


@pytest.mark.parametrize("value, expected", [
    (5, "5"),
    (-3, "-3"),
    ("s", '"s"'),
    ([], "[]"),
    ([1, 2], "[1, 2]"),
    ([1, "a", [2]], '[1, "a", [2]]'),
    ({}, "{}"),
    ({"a": 1, "b": "x"}, '{ a = 1, b = "x" }'),
    ([{"a": 1}], "[{ a = 1 }]"),
])
def test_format_inline(value, expected):
    """Значения в строчной форме."""
    assert format_inline(value) == expected


def test_empty_root_gives_empty_text():
    """Пустой словарь даёт пустой файл."""
    assert dump_toml({}) == ""


def test_scalars_and_arrays():
    """Скаляры и массивы записываются как ключ = значение."""
    text = dump_toml({"a": 1, "b": "x", "c": [1, 2]})
    assert text == 'a = 1\nb = "x"\nc = [1, 2]\n'


def test_nested_tables():
    """Вложенные словари становятся таблицами с точечным путём."""
    data = {"top": 1, "a": {"x": 1, "b": {"y": 2}}, "c": {"z": 3}}
    text = dump_toml(data)
    assert text == (
        "top = 1\n\n[a]\nx = 1\n\n[a.b]\ny = 2\n\n[c]\nz = 3\n"
    )


def test_scalars_go_before_subtables():
    """Скаляры идут до подтаблиц, даже если заданы после них."""
    data = {"sub": {"x": 1}, "late": 2}
    text = dump_toml(data)
    assert text.index("late") < text.index("[sub]")


def test_output_is_valid_toml():
    """Результат читается стандартным разборщиком TOML."""
    data = {
        "name": 'q"uote',
        "list": [1, "a", {"k": [1, 2]}],
        "tbl": {"inner": {"deep": 5}, "empty": {}},
    }
    assert tomllib.loads(dump_toml(data)) == data
