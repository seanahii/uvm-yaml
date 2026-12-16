"""CLI интерпретатора УВМ: двоичный файл -> выполнение -> XML-дамп."""

import argparse
import sys
from pathlib import Path

from uvm.dump import parse_range, write_dump
from uvm.errors import VmError
from uvm.machine import DATA_MEMORY_SIZE, run_program
from uvm.spec import COMMAND_SIZE


def build_arg_parser():
    """Создаёт разбор аргументов командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (вариант 28)",
    )
    parser.add_argument("binary", help="двоичный файл с программой")
    parser.add_argument("dump", help="путь к XML-файлу дампа памяти")
    parser.add_argument(
        "range", help="диапазон адресов START:END (END не включается)",
    )
    return parser


def main(argv=None):
    """Точка входа интерпретатора. Возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        addresses = parse_range(args.range, DATA_MEMORY_SIZE)
        code = Path(args.binary).read_bytes()
        machine = run_program(code)
        Path(args.dump).parent.mkdir(parents=True, exist_ok=True)
        write_dump(machine.data, addresses, args.dump)
    except (OSError, VmError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1
    print(f"Выполнено команд: {machine.pc // COMMAND_SIZE}")
    print(f"Дамп {addresses.start}:{addresses.stop} сохранён в {args.dump}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
