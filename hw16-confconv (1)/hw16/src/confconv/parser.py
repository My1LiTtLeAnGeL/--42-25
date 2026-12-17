"""Синтаксический разбор учебного языка с помощью библиотеки Lark."""
from functools import lru_cache
from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedInput

from .errors import ConfigSyntaxError

GRAMMAR_FILE = Path(__file__).with_name("grammar.lark")

TOKEN_NAMES = {
    "NUMBER": "число",
    "STRING": "строка",
    "NAME": "имя",
    "OPERATOR": "операция (+ - * / concat min)",
    "_VAR": "'var'",
    "_ASSIGN": "':='",
    "_ARROW": "'=>'",
    "_SEMI": "';'",
    "_COMMA": "','",
    "_DOT": "'.'",
    "_LBRACE": "'{'",
    "_RBRACE": "'}'",
    "_LSQB": "'['",
    "_RSQB": "']'",
    "_EXPR_OPEN": "'.('",
    "_EXPR_CLOSE": "').'",
    "$END": "конец текста",
}


@lru_cache(maxsize=1)
def create_parser():
    """Создаёт LALR-парсер по файлу грамматики (один раз)."""
    grammar = GRAMMAR_FILE.read_text(encoding="utf-8")
    return Lark(grammar, parser="lalr", propagate_positions=True)


def describe_expected(names):
    """Переводит имена терминалов Lark в читаемый список."""
    readable = {TOKEN_NAMES.get(name, name) for name in names}
    return ", ".join(sorted(readable))


def describe_error(error):
    """Строит сообщение на русском по ошибке разбора Lark."""
    if isinstance(error, UnexpectedCharacters):
        message = f"недопустимый символ {error.char!r}"
        expected = error.allowed
    else:
        token = error.token
        if token.type == "$END":
            message = "неожиданный конец текста"
        else:
            message = f"неожиданная лексема {str(token)!r}"
        expected = error.expected
    if expected:
        message += f"; ожидалось: {describe_expected(expected)}"
    return message


def parse_text(text):
    """Разбирает текст и возвращает дерево или ConfigSyntaxError."""
    try:
        return create_parser().parse(text)
    except UnexpectedInput as error:
        message = describe_error(error)
        raise ConfigSyntaxError(message, error.line, error.column) from error
