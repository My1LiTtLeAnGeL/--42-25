"""Операции и функции константных выражений."""
import operator
from functools import reduce

from .errors import ConfigEvalError

MIN_BINARY_ARGS = 2
MIN_UNARY_ARGS = 1


def divide(left, right):
    """Целочисленное деление с округлением вниз."""
    if not right:
        raise ConfigEvalError("деление на ноль")
    return left // right


ARITHMETIC = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": divide,
}


def require_count(name, args, minimum):
    """Проверяет, что аргументов не меньше минимума."""
    if len(args) < minimum:
        raise ConfigEvalError(
            f"операция '{name}' требует аргументов: не меньше {minimum}"
        )


def require_numbers(name, args):
    """Проверяет, что все аргументы - числа."""
    for arg in args:
        if not isinstance(arg, int):
            raise ConfigEvalError(
                f"операция '{name}' принимает только числа"
            )


def concat(args):
    """Склеивает строки со строками или массивы с массивами."""
    require_count("concat", args, MIN_BINARY_ARGS)
    if all(isinstance(arg, str) for arg in args):
        return "".join(args)
    if all(isinstance(arg, list) for arg in args):
        return [item for arg in args for item in arg]
    raise ConfigEvalError(
        "concat принимает только строки или только массивы"
    )


def minimum(args):
    """Возвращает наименьшее из чисел."""
    require_count("min", args, MIN_UNARY_ARGS)
    require_numbers("min", args)
    return min(args)


def arithmetic(name, args):
    """Левоассоциативно применяет арифметическую операцию."""
    require_count(name, args, MIN_BINARY_ARGS)
    require_numbers(name, args)
    return reduce(ARITHMETIC[name], args)


def apply_operation(name, args):
    """Выполняет операцию по имени над списком значений."""
    if name in ARITHMETIC:
        return arithmetic(name, args)
    if name == "concat":
        return concat(args)
    return minimum(args)
