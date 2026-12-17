"""Тесты вычисления значений и констант."""
import pytest

from confconv.errors import ConfigEvalError
from helpers import run, value_of

CHAIN_RESULT = 12
INCREMENT_RESULT = 6
ERROR_LINE = 3


@pytest.mark.parametrize("text, expected", [
    ("0x1F", 31),
    ("0XfF", 255),
    ("0x0", 0),
    ("0x00A", 10),
])
def test_numbers(text, expected):
    """Шестнадцатеричные числа переводятся в int."""
    assert value_of(text) == expected


@pytest.mark.parametrize("text, expected", [
    ('"abc"', "abc"),
    ('""', ""),
    ('"Привет, мир"', "Привет, мир"),
    ('"a => b; {c}"', "a => b; {c}"),
])
def test_strings(text, expected):
    """Строки возвращаются без кавычек."""
    assert value_of(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("{ }", []),
    ("{ 0x1 }", [1]),
    ("{ 0x1. 0x2. 0x3 }", [1, 2, 3]),
    ("{ 0x1. 0x2. }", [1, 2]),
    ('{ 0x1. "a" }', [1, "a"]),
    ("{ { 0x1 }. { 0x2. 0x3 } }", [[1], [2, 3]]),
    ("{ [ a => 0x1 ]. [ b => 0x2 ] }", [{"a": 1}, {"b": 2}]),
])
def test_arrays(text, expected):
    """Массивы с разным содержимым."""
    assert value_of(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("[ ]", {}),
    ("[ a => 0x1 ]", {"a": 1}),
    ("[ a => 0x1, b => 0x2, ]", {"a": 1, "b": 2}),
    ("[ a => [ b => [ c => 0x3 ] ] ]", {"a": {"b": {"c": 3}}}),
    ('[ a => { 0x1 }, b => "s" ]', {"a": [1], "b": "s"}),
])
def test_dictionaries(text, expected):
    """Словари, в том числе вложенные."""
    assert value_of(text) == expected


def test_dictionary_keeps_order():
    """Порядок ключей сохраняется."""
    result = run("[ z => 0x1, a => 0x2, m => 0x3 ]")
    assert list(result) == ["z", "a", "m"]


@pytest.mark.parametrize("declaration, expected", [
    ("var x := 0x10;", 16),
    ('var x := "str";', "str"),
    ("var x := { 0x1. 0x2 };", [1, 2]),
    ("var x := [ k => 0x1 ];", {"k": 1}),
    ("var x := .(+ 0x1 0x2).;", 3),
])
def test_constant_declaration(declaration, expected):
    """Константы любых типов можно объявлять и читать."""
    assert value_of(".(x).", declaration) == expected


def test_constant_uses_other_constant():
    """Константа может зависеть от ранее объявленной."""
    prefix = "var a := 0x2; var b := .(* a 0x5).; var c := .(+ a b).;"
    assert value_of(".(c).", prefix) == CHAIN_RESULT


def test_constant_inside_containers():
    """Константы подставляются в массивы и словари."""
    prefix = "var n := 0x7;"
    assert value_of("{ .(n). . .(n). }", prefix) == [7, 7]
    assert value_of("[ k => .(n). ]", prefix) == {"k": 7}


@pytest.mark.parametrize("expr, expected", [
    ("+ 0x1 0x2", 3),
    ("+ 0x1 0x2 0x3", 6),
    ("- 0xA 0x3", 7),
    ("- 0xA 0x3 0x2", 5),
    ("- 0x1 0x5", -4),
    ("* 0x3 0x4", 12),
    ("* 0x2 0x3 0x4", 24),
    ("/ 0x14 0x4", 5),
    ("/ 0x7 0x2", 3),
    ("min 0x5 0x2 0x9", 2),
    ("min 0x5", 5),
    ('concat "ab" "cd"', "abcd"),
    ('concat "a" "b" "c"', "abc"),
    ("concat { 0x1 } { 0x2. 0x3 }", [1, 2, 3]),
    ("+ 0x1 .(* 0x2 0x3).", 7),
    ("min .(+ 0x1 0x1). 0x5", 2),
    ('concat "n=" "x"', "n=x"),
])
def test_operations(expr, expected):
    """Все операции языка, в том числе вложенные выражения."""
    assert value_of(f".({expr}).") == expected


def test_operation_with_constants():
    """Операции работают над константами."""
    prefix = 'var a := 0x5; var s := "id";'
    assert value_of(".(+ a 0x1).", prefix) == INCREMENT_RESULT
    assert value_of('.(concat s "_1").', prefix) == "id_1"


@pytest.mark.parametrize("text", [
    "0x1",
    '"строка"',
    "{ 0x1 }",
    "var x := 0x1; .(x).",
])
def test_root_must_be_dictionary(text):
    """Корневое значение обязано быть словарём."""
    with pytest.raises(ConfigEvalError):
        run(text)


@pytest.mark.parametrize("text", [
    "[ a => .(x). ]",
    "var x := .(x).; [ ]",
    "[ a => 0x1, a => 0x2 ]",
    "var x := 0x1; var x := 0x2; [ ]",
    "[ a => .(+ 0x1 \"s\"). ]",
    "[ a => .(/ 0x1 0x0). ]",
    "[ a => .(+ 0x1). ]",
    '[ a => .(concat "a" 0x1). ]',
    '[ a => .(concat "a"). ]',
    '[ a => .(min "a"). ]',
    "[ a => .(min { 0x1 }). ]",
    "[ a => .(+ y 0x1). ]",
])
def test_evaluation_errors(text):
    """Семантические ошибки дают ConfigEvalError."""
    with pytest.raises(ConfigEvalError):
        run(text)


def test_evaluation_error_has_line():
    """Ошибка вычисления сообщает номер строки."""
    with pytest.raises(ConfigEvalError) as info:
        run("[\n  a => 0x1,\n  b => .(/ 0x1 0x0).\n]")
    assert info.value.line == ERROR_LINE
    assert "деление на ноль" in str(info.value)
