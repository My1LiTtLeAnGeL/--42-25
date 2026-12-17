"""Общие функции для тестов."""
from confconv.evaluator import Evaluator
from confconv.parser import parse_text


def run(text):
    """Разбирает и вычисляет текст, возвращает python-словарь."""
    return Evaluator().visit(parse_text(text))


def value_of(expr, prefix=""):
    """Вычисляет одно значение, помещая его в словарь [ v => ... ]."""
    return run(f"{prefix}[ v => {expr} ]")["v"]
