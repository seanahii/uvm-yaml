"""Тесты перевода команд в машинный код."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import asm
from uvm.encoder import encode_instruction, encode_program, format_bytes
from uvm.parser import parse_file

SPEC_FILE = "examples/spec_tests.yaml"

SPEC_BYTES = [
    "0x8A, 0x92, 0x01, 0x00",
    "0x4E, 0x03, 0x00, 0x00",
    "0x77, 0x02, 0x00, 0x00",
    "0x59, 0x83, 0x03, 0x00",
]

SPEC_SIZE = 16


class EncoderTest(unittest.TestCase):
    """Проверки транслятора промежуточного представления в байты."""

    def test_spec_bytes(self):
        """Каждая команда кодируется как в тесте из спецификации."""
        program = parse_file(SPEC_FILE)
        self.assertEqual(
            [format_bytes(encode_instruction(item)) for item in program],
            SPEC_BYTES,
        )

    def test_program_size(self):
        """Четыре команды по 4 байта дают 16 байт."""
        code = encode_program(parse_file(SPEC_FILE))
        self.assertEqual(len(code), SPEC_SIZE)

    def test_cli_writes_binary(self):
        """CLI пишет файл, а в режиме --test печатает байты и размер."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spec.bin"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                status = asm.main([SPEC_FILE, str(out), "--test"])
            self.assertEqual(status, 0)
            self.assertEqual(len(out.read_bytes()), SPEC_SIZE)
        lines = stdout.getvalue().splitlines()
        self.assertEqual(lines[:len(SPEC_BYTES)], SPEC_BYTES)
        self.assertIn(f"{SPEC_SIZE} байт", lines[-1])


if __name__ == "__main__":
    unittest.main()
