"""Классы ошибок инструмента."""


class ConfigError(Exception):
    """Базовая ошибка преобразования конфигурации."""

    def __init__(self, message, line=None, column=None):
        """Запоминает текст ошибки и позицию в исходном тексте."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        """Возвращает сообщение вида «строка 3, столбец 5: ...»."""
        if self.line is None:
            return self.message
        place = f"строка {self.line}"
        if self.column is not None:
            place += f", столбец {self.column}"
        return f"{place}: {self.message}"


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigEvalError(ConfigError):
    """Ошибка вычисления константы или недопустимое значение."""
