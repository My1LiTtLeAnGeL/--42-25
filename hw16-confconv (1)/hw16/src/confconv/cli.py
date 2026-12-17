"""Интерфейс командной строки."""
import argparse
import sys
from pathlib import Path

from .errors import ConfigError
from .evaluator import Evaluator
from .parser import parse_text
from .toml_writer import dump_toml

EXIT_OK = 0
EXIT_ERROR = 1


def convert(text):
    """Преобразует текст на учебном языке в текст TOML."""
    tree = parse_text(text)
    data = Evaluator().visit(tree)
    return dump_toml(data)


def create_arg_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confconv",
        description="Конвертер учебного конфигурационного языка в TOML.",
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="путь к входному файлу на учебном языке",
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="путь к выходному файлу TOML",
    )
    return parser


def main(argv=None):
    """Запускает преобразование, возвращает код завершения."""
    args = create_arg_parser().parse_args(argv)
    try:
        text = Path(args.input).read_text(encoding="utf-8")
        result = convert(text)
        Path(args.output).write_text(result, encoding="utf-8")
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (OSError, UnicodeDecodeError) as error:
        print(f"Ошибка ввода-вывода: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
