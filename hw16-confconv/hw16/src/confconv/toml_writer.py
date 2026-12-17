"""Запись python-значений в формат TOML."""

ESCAPES = {
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
}


def quote_string(text):
    """Оформляет строку как базовую строку TOML с экранированием."""
    parts = []
    for char in text:
        if char in ESCAPES:
            parts.append(ESCAPES[char])
        elif not char.isprintable():
            parts.append(f"\\U{ord(char):08x}")
        else:
            parts.append(char)
    return '"' + "".join(parts) + '"'


def format_inline(value):
    """Форматирует значение в одну строку (для массивов и таблиц)."""
    if isinstance(value, dict):
        items = [f"{key} = {format_inline(item)}"
                 for key, item in value.items()]
        return "{ " + ", ".join(items) + " }" if items else "{}"
    if isinstance(value, list):
        return "[" + ", ".join(format_inline(item) for item in value) + "]"
    if isinstance(value, str):
        return quote_string(value)
    return str(value)


def format_table(table, path=()):
    """Возвращает строки TOML для таблицы и вложенных таблиц."""
    lines = []
    subtables = []
    for key, value in table.items():
        if isinstance(value, dict):
            subtables.append((key, value))
        else:
            lines.append(f"{key} = {format_inline(value)}")
    for key, value in subtables:
        new_path = path + (key,)
        lines.append("")
        lines.append("[" + ".".join(new_path) + "]")
        lines.extend(format_table(value, new_path))
    return lines


def dump_toml(data):
    """Преобразует корневой словарь в текст TOML."""
    lines = format_table(data)
    text = "\n".join(lines).lstrip("\n")
    return text + "\n" if text else ""
