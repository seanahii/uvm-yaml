"""Тесты интерпретатора: память, базовые команды и XML-дамп."""

import contextlib
import io
import tempfile
import unittest
import xml.etree.ElementTree as element_tree
from pathlib import Path

import vm
from uvm.dump import parse_range
from uvm.encoder import encode_program
from uvm.errors import VmError
from uvm.machine import Machine, run_program
from uvm.parser import parse_file, parse_source

COPY_FILE = "examples/copy_array.yaml"
COPY_VALUES = [11, 22, 333, 4444, 55555, 666666]
COPY_SOURCE = 0
COPY_TARGET = 8
MEMORY_SIZE = 64


def assemble(text):
    """Ассемблирует YAML-текст программы в машинный код."""
    return encode_program(parse_source(text))


class MachineTest(unittest.TestCase):
    """Проверки модели памяти и цикла интерпретации."""

    def test_load_const(self):
        """``load`` кладёт константу в регистр."""
        machine = run_program(assemble("- load: {reg: 5, value: 805}"))
        self.assertEqual(machine.registers[5], 805)

    def test_write_then_read(self):
        """Значение, записанное в память, читается обратно."""
        machine = run_program(assemble(
            "- load: {reg: 1, value: 77}\n"
            "- load: {reg: 2, value: 10}\n"
            "- write: {from: 1, addr: 2}\n"
            "- read: {addr: 2, to: 3}\n"
        ))
        self.assertEqual(machine.data[10], 77)
        self.assertEqual(machine.registers[3], 77)

    def test_code_and_data_separated(self):
        """Запись в память данных не меняет память команд."""
        code = assemble(
            "- load: {reg: 1, value: 1}\n- write: {from: 1, addr: 0}\n"
        )
        machine = run_program(code)
        self.assertEqual(machine.code, code)
        self.assertEqual(machine.data[0], 1)

    def test_address_out_of_memory(self):
        """Обращение за пределы памяти данных - ошибка выполнения."""
        code = assemble(
            "- load: {reg: 1, value: 5000}\n- read: {addr: 1, to: 2}\n"
        )
        with self.assertRaises(VmError):
            run_program(code)

    def test_copy_array(self):
        """Тестовая программа копирует массив на другой адрес."""
        code = encode_program(parse_file(COPY_FILE))
        data = run_program(code, MEMORY_SIZE).data
        count = len(COPY_VALUES)
        self.assertEqual(data[COPY_SOURCE:COPY_SOURCE + count], COPY_VALUES)
        self.assertEqual(data[COPY_TARGET:COPY_TARGET + count], COPY_VALUES)

    def test_empty_program(self):
        """Пустая программа завершается сразу."""
        machine = Machine(b"")
        machine.run()
        self.assertEqual(machine.pc, 0)


class DumpTest(unittest.TestCase):
    """Проверки диапазона адресов и XML-дампа."""

    def test_parse_range(self):
        """``0:16`` - адреса с 0 по 15."""
        self.assertEqual(parse_range("0:16", MEMORY_SIZE), range(0, 16))

    def test_bad_range(self):
        """Пустой, перевёрнутый или слишком большой диапазон - ошибка."""
        for text in ("5:5", "9:3", "0:65", "abc", "1:2:3"):
            with self.subTest(text=text), self.assertRaises(VmError):
                parse_range(text, MEMORY_SIZE)

    def test_cli_dump(self):
        """CLI выполняет программу и сохраняет XML-дамп диапазона."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "copy.bin"
            dump = Path(tmp) / "dump.xml"
            binary.write_bytes(encode_program(parse_file(COPY_FILE)))
            with contextlib.redirect_stdout(io.StringIO()):
                status = vm.main([str(binary), str(dump), "8:14"])
            self.assertEqual(status, 0)
            root = element_tree.parse(dump).getroot()
        cells = {
            int(cell.get("address")): int(cell.text)
            for cell in root.iter("cell")
        }
        self.assertEqual(root.tag, "memory")
        self.assertEqual(list(cells), list(range(8, 14)))
        self.assertEqual(list(cells.values()), COPY_VALUES)


if __name__ == "__main__":
    unittest.main()
