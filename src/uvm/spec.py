"""Спецификация команд учебной виртуальной машины (вариант 28).

Каждая команда занимает 4 байта. Поля упакованы в одно целое число,
которое хранится в порядке little-endian. Поле A всегда содержит код
операции и занимает биты 0-2.
"""

from dataclasses import dataclass

COMMAND_SIZE = 4
REGISTER_COUNT = 16


@dataclass(frozen=True)
class Field:
    """Битовое поле команды с границами ``low``..``high`` включительно."""

    name: str
    low: int
    high: int

    @property
    def width(self):
        """Возвращает ширину поля в битах."""
        return self.high - self.low + 1

    @property
    def max_value(self):
        """Возвращает наибольшее значение, которое помещается в поле."""
        return (1 << self.width) - 1

    def fits(self, value):
        """Проверяет, помещается ли неотрицательное ``value`` в поле."""
        return 0 <= value <= self.max_value

    def pack(self, value):
        """Сдвигает ``value`` на позицию поля внутри слова команды."""
        return value << self.low

    def extract(self, word):
        """Извлекает значение поля из слова команды ``word``."""
        return (word >> self.low) & self.max_value


@dataclass(frozen=True)
class CommandSpec:
    """Описание команды: мнемоника, код операции и аргументы.

    ``args`` - кортеж пар (имя аргумента в ассемблере, битовое поле).
    """

    mnemonic: str
    opcode: int
    args: tuple

    @property
    def arg_names(self):
        """Возвращает имена аргументов команды в порядке спецификации."""
        return tuple(name for name, _ in self.args)

    @property
    def fields(self):
        """Возвращает все поля команды, начиная с поля кода операции A."""
        return (OPCODE_FIELD,) + tuple(field for _, field in self.args)


OPCODE_FIELD = Field("A", 0, 2)

COMMANDS = {
    "load": CommandSpec(
        "load", 2,
        (("reg", Field("B", 3, 6)), ("value", Field("C", 7, 29))),
    ),
    "read": CommandSpec(
        "read", 6,
        (("addr", Field("B", 3, 6)), ("to", Field("C", 7, 10))),
    ),
    "write": CommandSpec(
        "write", 7,
        (("from", Field("B", 3, 6)), ("addr", Field("C", 7, 10))),
    ),
    "bswap": CommandSpec(
        "bswap", 1,
        (
            ("offset", Field("B", 3, 9)),
            ("base", Field("C", 10, 13)),
            ("dest", Field("D", 14, 17)),
        ),
    ),
}

COMMANDS_BY_OPCODE = {spec.opcode: spec for spec in COMMANDS.values()}
