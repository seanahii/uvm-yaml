"""Перевод промежуточного представления в машинный код УВМ."""

from uvm.spec import COMMAND_SIZE, COMMANDS

BYTE_ORDER = "little"


def encode_instruction(instruction):
    """Возвращает 4 байта машинного кода для одной команды."""
    spec = COMMANDS[instruction.mnemonic]
    word = 0
    for bit_field in spec.fields:
        word |= bit_field.pack(instruction.fields[bit_field.name])
    return word.to_bytes(COMMAND_SIZE, BYTE_ORDER)


def encode_program(program):
    """Возвращает машинный код всей программы одной строкой байтов."""
    return b"".join(encode_instruction(item) for item in program)


def format_bytes(data):
    """Форматирует байты как в спецификации: ``0x8A, 0x92, ...``."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
