"""Вычисление дерева разбора: значения и константы."""
from lark.visitors import Interpreter

from .errors import ConfigEvalError
from .operations import apply_operation

HEX_BASE = 16


def make_error(tree, message):
    """Создаёт ошибку вычисления с позицией узла дерева."""
    meta = tree.meta
    line = getattr(meta, "line", None)
    column = getattr(meta, "column", None)
    return ConfigEvalError(message, line, column)


class Evaluator(Interpreter):
    """Обходит дерево разбора и строит python-значения."""

    def __init__(self):
        """Создаёт пустую таблицу констант."""
        super().__init__()
        self.constants = {}

    def start(self, tree):
        """Выполняет объявления и возвращает корневой словарь."""
        *declarations, root = tree.children
        for declaration in declarations:
            self.visit(declaration)
        result = self.visit(root)
        if not isinstance(result, dict):
            raise make_error(root, "корневое значение должно быть словарём")
        return result

    def declaration(self, tree):
        """Запоминает значение константы."""
        name_token, value_tree = tree.children
        name = str(name_token)
        if name in self.constants:
            raise make_error(tree, f"константа '{name}' уже объявлена")
        self.constants[name] = self.visit(value_tree)

    def number(self, tree):
        """Переводит шестнадцатеричное число в int."""
        return int(str(tree.children[0]), HEX_BASE)

    def string(self, tree):
        """Возвращает строку без кавычек."""
        return str(tree.children[0])[1:-1]

    def array(self, tree):
        """Вычисляет элементы массива."""
        return [self.visit(child) for child in tree.children]

    def dictionary(self, tree):
        """Собирает словарь и проверяет повторы ключей."""
        result = {}
        for pair in tree.children:
            key, value = self.visit(pair)
            if key in result:
                raise make_error(pair, f"ключ '{key}' повторяется")
            result[key] = value
        return result

    def pair(self, tree):
        """Возвращает пару (ключ, значение)."""
        key, value_tree = tree.children
        return str(key), self.visit(value_tree)

    def const_expr(self, tree):
        """Вычисляет константное выражение .( ... )."""
        return self.visit(tree.children[0])

    def ref(self, tree):
        """Подставляет значение ранее объявленной константы."""
        name = str(tree.children[0])
        if name not in self.constants:
            raise make_error(tree, f"константа '{name}' не объявлена")
        return self.constants[name]

    def call(self, tree):
        """Применяет операцию к вычисленным операндам."""
        operation, *operands = tree.children
        arguments = [self.visit(operand) for operand in operands]
        try:
            return apply_operation(str(operation), arguments)
        except ConfigEvalError as error:
            raise make_error(tree, error.message) from error
