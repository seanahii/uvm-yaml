"""CLI ассемблера УВМ: YAML-программа -> двоичный файл."""

import argparse
import sys
from pathlib import Path

from uvm.encoder import encode_instruction, encode_program, format_bytes
from uvm.errors import AsmError
from uvm.parser import parse_file


def build_arg_parser():
    """Создаёт разбор аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (вариант 28)",
    )
    parser.add_argument("source", help="путь к программе на YAML")
    parser.add_argument("output", help="путь к двоичному файлу-результату")
    parser.add_argument(
        "-t", "--test", action="store_true",
        help="режим тестирования: вывести машинный код по командам",
    )
    return parser


def write_binary(path, code):
    """Записывает машинный код ``code`` в файл ``path``."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(code)


def main(argv=None):
    """Точка входа ассемблера. Возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_file(args.source)
        code = encode_program(program)
        write_binary(args.output, code)
    except (OSError, AsmError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(format_bytes(encode_instruction(instruction)))
    print(f"Размер двоичного файла: {len(code)} байт")
    return 0


if __name__ == "__main__":
    sys.exit(main())
