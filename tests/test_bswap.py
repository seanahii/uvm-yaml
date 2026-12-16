"""Тесты команды bswap() (этап 4)."""

import unittest

from uvm.encoder import encode_program
from uvm.machine import bswap, run_program
from uvm.parser import parse_file, parse_source

BSWAP_FILE = "examples/bswap_test.yaml"

BSWAP_CASES = [
    (0x00123456, 0x56341200),
    (0x000000FF, 0xFF000000),
    (0x007F0001, 0x01007F00),
    (0x00000000, 0x00000000),
]

RESULT_START = 4


class BswapTest(unittest.TestCase):
    """Проверки вычисления и выполнения команды bswap()."""

    def test_bswap_function(self):
        """Функция bswap разворачивает байты 32-битного слова."""
        for value, expected in BSWAP_CASES:
            with self.subTest(value=hex(value)):
                self.assertEqual(bswap(value), expected)

    def test_bswap_is_involution(self):
        """Двойной bswap возвращает исходное значение."""
        for value in (0x12345678, 0xDEADBEEF, 0x80000001):
            self.assertEqual(bswap(bswap(value)), value)

    def test_bswap_program(self):
        """Тестовая программа сохраняет результаты в mem[4..7]."""
        code = encode_program(parse_file(BSWAP_FILE))
        data = run_program(code).data
        sources = [value for value, _ in BSWAP_CASES]
        results = [expected for _, expected in BSWAP_CASES]
        count = len(BSWAP_CASES)
        self.assertEqual(data[:count], sources)
        self.assertEqual(data[RESULT_START:RESULT_START + count], results)

    def test_offset_from_base(self):
        """Адрес операнда - сумма регистра base и смещения offset."""
        code = encode_program(parse_source(
            "- load: {reg: 1, value: 0x0A0B0C}\n"
            "- load: {reg: 2, value: 100}\n"
            "- write: {from: 1, addr: 2}\n"
            "- load: {reg: 3, value: 90}\n"
            "- load: {reg: 4, value: 200}\n"
            "- bswap: {offset: 10, base: 3, dest: 4}\n"
        ))
        data = run_program(code).data
        self.assertEqual(data[200], 0x0C0B0A00)


if __name__ == "__main__":
    unittest.main()
