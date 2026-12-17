"""Тесты синтаксического разбора."""
import pytest

from confconv.errors import ConfigSyntaxError
from confconv.parser import parse_text

ERROR_LINE = 3

VALID_TEXTS = [
    "[ ]",
    "[]",
    "[ a => 0x1 ]",
    "[ a => 0XaB, b => 0x0f ]",
    '[ a => "строка" ]',
    '[ a => "" ]',
    "[ a => { } ]",
    "[ a => { 0x1. 0x2. 0x3 } ]",
    "[ a => { 0x1. 0x2. } ]",
    "[ a => [ b => [ c => 0x1 ] ] ]",
    "[ a => 0x1, ]",
    "var x := 0x1; [ a => .(x). ]",
    "var x := 0x1; var y := .(+ x 0x2).; [ a => .(y). ]",
    "[ a => .(+ 0x1 .(* 0x2 0x3).). ]",
    '[ a => .(concat "a" "b"). ]',
    "[ a => .(min 0x1 0x2 0x3). ]",
    "[ var_1 => 0x1, min => 0x2, minimum => 0x3 ]",
    "  [\n  a => 0x1\n  ]\n",
]

INVALID_TEXTS = [
    "",
    "[ a => 0x1",
    "[ A => 0x1 ]",
    "[ 1a => 0x1 ]",
    "[ a = 0x1 ]",
    "[ a => 12 ]",
    "[ a => 0xZZ ]",
    '[ a => "не закрыта ]',
    "[ a => { 0x1 0x2 } ]",
    "[ a => { 0x1, 0x2 } ]",
    "[ a => 0x1; ]",
    "[ a => 0x1, , ]",
    "var x := 0x1 [ ]",
    "var x = 0x1; [ ]",
    "var X := 0x1; [ ]",
    "[ ] [ ]",
    "[ a => .(+ 0x1 0x2) ]",
    "[ a => .(+). ]",
    "[ a => .(). ]",
    "[ a => .(^ 0x1 0x2). ]",
    "NB. комментарий\n[ ]",
]


@pytest.mark.parametrize("text", VALID_TEXTS)
def test_valid_text_is_parsed(text):
    """Корректные тексты разбираются без ошибок."""
    assert parse_text(text).data == "start"


@pytest.mark.parametrize("text", INVALID_TEXTS)
def test_invalid_text_raises_syntax_error(text):
    """Некорректные тексты дают ConfigSyntaxError."""
    with pytest.raises(ConfigSyntaxError):
        parse_text(text)


def test_error_message_has_position():
    """В сообщении об ошибке есть строка и столбец."""
    text = "[\n  a => 0x1,\n  b => 12\n]"
    with pytest.raises(ConfigSyntaxError) as info:
        parse_text(text)
    assert info.value.line == ERROR_LINE
    assert "строка 3" in str(info.value)


def test_error_message_lists_expected_tokens():
    """Сообщение содержит перечень ожидаемых лексем."""
    with pytest.raises(ConfigSyntaxError) as info:
        parse_text("var x := 0x1 [ ]")
    assert "ожидалось" in str(info.value)
    assert "';'" in str(info.value)
