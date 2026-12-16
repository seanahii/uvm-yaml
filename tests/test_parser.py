"""Тесты разбора YAML-ассемблера в промежуточное представление."""

import unittest

from uvm.errors import AsmError
from uvm.parser import parse_file, parse_source

SPEC_FILE = "examples/spec_tests.yaml"

SPEC_FIELDS = [
    "A=2, B=1, C=805",
    "A=6, B=9, C=6",
    "A=7, B=14, C=4",
    "A=1, B=107, C=0, D=14",
]


class ParserTest(unittest.TestCase):
    """Проверки транслятора YAML -> промежуточное представление."""

    def test_spec_program_fields(self):
        """Поля команд совпадают с тестами из спецификации УВМ."""
        program = parse_file(SPEC_FILE)
        self.assertEqual(
            [item.format_fields() for item in program], SPEC_FIELDS,
        )

    def test_mnemonics(self):
        """Мнемоники сохраняются в промежуточном представлении."""
        program = parse_file(SPEC_FILE)
        self.assertEqual(
            [item.mnemonic for item in program],
            ["load", "read", "write", "bswap"],
        )

    def test_empty_program(self):
        """Пустой файл даёт пустую программу."""
        self.assertEqual(parse_source(""), [])

    def test_unknown_mnemonic(self):
        """Неизвестная мнемоника - ошибка ассемблирования."""
        with self.assertRaises(AsmError):
            parse_source("- jump: {to: 1}")

    def test_missing_argument(self):
        """Пропущенный аргумент - ошибка ассемблирования."""
        with self.assertRaises(AsmError):
            parse_source("- load: {reg: 1}")

    def test_extra_argument(self):
        """Лишний аргумент - ошибка ассемблирования."""
        with self.assertRaises(AsmError):
            parse_source("- read: {addr: 1, to: 2, x: 3}")

    def test_value_out_of_range(self):
        """Регистр 16 не помещается в 4-битное поле."""
        with self.assertRaises(AsmError):
            parse_source("- load: {reg: 16, value: 0}")

    def test_not_a_number(self):
        """Строка вместо числа - ошибка ассемблирования."""
        with self.assertRaises(AsmError):
            parse_source("- load: {reg: r1, value: 0}")

    def test_not_a_list(self):
        """Программа обязана быть списком."""
        with self.assertRaises(AsmError):
            parse_source("load: {reg: 1, value: 2}")

    def test_hex_literals(self):
        """YAML-литералы 0x.. допускаются как значения."""
        [item] = parse_source("- load: {reg: 0x2, value: 0x7FFFFF}")
        self.assertEqual(item.format_fields(), "A=2, B=2, C=8388607")


if __name__ == "__main__":
    unittest.main()
