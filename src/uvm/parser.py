"""Разбор программы на YAML-ассемблере в промежуточное представление."""

import yaml

from uvm.errors import AsmError
from uvm.ir import Instruction
from uvm.spec import COMMANDS


def parse_source(text):
    """Переводит текст программы в список объектов ``Instruction``.

    Программа - это YAML-список, каждый элемент которого имеет вид
    ``мнемоника: {аргумент: значение, ...}``.
    """
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as err:
        raise AsmError(f"некорректный YAML: {err}") from err
    if data is None:
        return []
    if not isinstance(data, list):
        raise AsmError("программа должна быть YAML-списком команд")
    return [
        parse_item(item, number)
        for number, item in enumerate(data, start=1)
    ]


def parse_file(path):
    """Читает файл ``path`` и разбирает его через ``parse_source``."""
    with open(path, encoding="utf-8") as source:
        return parse_source(source.read())


def parse_item(item, number):
    """Разбирает один элемент списка - команду с номером ``number``."""
    try:
        [(mnemonic, args)] = item.items()
    except (AttributeError, ValueError) as err:
        raise AsmError(
            f"команда {number}: ожидается запись "
            "'мнемоника: {аргумент: значение}'"
        ) from err
    spec = COMMANDS.get(mnemonic)
    if spec is None:
        known = ", ".join(COMMANDS)
        raise AsmError(
            f"команда {number}: неизвестная мнемоника '{mnemonic}' "
            f"(доступны: {known})"
        )
    check_arg_names(spec, args, number)
    fields = {"A": spec.opcode}
    for name, bit_field in spec.args:
        fields[bit_field.name] = check_value(
            args[name], bit_field, f"команда {number}, аргумент '{name}'"
        )
    return Instruction(mnemonic, fields)


def check_arg_names(spec, args, number):
    """Проверяет, что у команды заданы ровно нужные аргументы."""
    if not isinstance(args, dict):
        raise AsmError(
            f"команда {number}: аргументы '{spec.mnemonic}' "
            "задаются словарём"
        )
    expected = set(spec.arg_names)
    missing = sorted(expected - set(args))
    extra = sorted(set(args) - expected, key=str)
    if missing:
        raise AsmError(
            f"команда {number}: не хватает аргументов {missing}"
        )
    if extra:
        raise AsmError(f"команда {number}: лишние аргументы {extra}")


def check_value(value, bit_field, where):
    """Проверяет, что ``value`` - целое число, помещающееся в поле."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise AsmError(f"{where}: ожидается целое число, получено {value!r}")
    if not bit_field.fits(value):
        raise AsmError(
            f"{where}: значение {value} не помещается в поле "
            f"{bit_field.name} (0..{bit_field.max_value})"
        )
    return value
