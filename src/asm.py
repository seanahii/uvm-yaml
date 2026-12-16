"""CLI ассемблера УВМ: YAML-программа -> промежуточное представление."""

import argparse
import sys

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
        help="режим тестирования: вывести промежуточное представление",
    )
    return parser


def main(argv=None):
    """Точка входа ассемблера. Возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        program = parse_file(args.source)
    except (OSError, AsmError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in program:
            print(instruction.format_fields())
    return 0


if __name__ == "__main__":
    sys.exit(main())
