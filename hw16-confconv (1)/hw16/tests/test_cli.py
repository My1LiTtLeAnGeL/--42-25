"""Тесты интерфейса командной строки."""
import tomllib

import pytest

from confconv.cli import EXIT_ERROR, EXIT_OK, convert, main

SOURCE = 'var p := 0x10; [ port => .(p)., name => "srv" ]'
PORT = 16
USAGE_ERROR_CODE = 2


def test_convert_returns_toml():
    """convert возвращает корректный TOML."""
    result = tomllib.loads(convert(SOURCE))
    assert result == {"port": 16, "name": "srv"}


def test_main_writes_output_file(tmp_path):
    """main читает входной файл и пишет выходной."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.toml"
    source.write_text(SOURCE, encoding="utf-8")
    code = main(["-i", str(source), "-o", str(target)])
    assert code == EXIT_OK
    assert tomllib.loads(target.read_text("utf-8"))["port"] == PORT


def test_main_accepts_long_keys(tmp_path):
    """Работают длинные ключи --input и --output."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.toml"
    source.write_text("[ a => 0x1 ]", encoding="utf-8")
    code = main(["--input", str(source), "--output", str(target)])
    assert code == EXIT_OK
    assert target.read_text("utf-8") == "a = 1\n"


def test_syntax_error_reported(tmp_path, capsys):
    """Синтаксическая ошибка: сообщение в stderr, файл не создан."""
    source = tmp_path / "in.conf"
    target = tmp_path / "out.toml"
    source.write_text("[ a => 12 ]", encoding="utf-8")
    code = main(["-i", str(source), "-o", str(target)])
    assert code == EXIT_ERROR
    assert "Ошибка" in capsys.readouterr().err
    assert not target.exists()


def test_evaluation_error_reported(tmp_path, capsys):
    """Ошибка вычисления тоже даёт код 1 и сообщение."""
    source = tmp_path / "in.conf"
    source.write_text("[ a => .(zz). ]", encoding="utf-8")
    code = main(["-i", str(source), "-o", str(tmp_path / "o.toml")])
    assert code == EXIT_ERROR
    assert "не объявлена" in capsys.readouterr().err


def test_missing_input_file(tmp_path, capsys):
    """Отсутствующий входной файл не роняет программу."""
    code = main(["-i", str(tmp_path / "no.conf"), "-o", str(tmp_path / "o")])
    assert code == EXIT_ERROR
    assert "ввода-вывода" in capsys.readouterr().err


def test_arguments_are_required():
    """Без ключей argparse завершает работу с кодом 2."""
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == USAGE_ERROR_CODE
