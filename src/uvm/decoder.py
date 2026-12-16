"""Перевод машинного кода УВМ обратно в промежуточное представление."""

from uvm.errors import VmError
from uvm.ir import Instruction
from uvm.spec import COMMAND_SIZE, COMMANDS_BY_OPCODE, OPCODE_FIELD

BYTE_ORDER = "little"


def decode_instruction(chunk):
    """Декодирует 4 байта ``chunk`` в объект ``Instruction``."""
    if len(chunk) != COMMAND_SIZE:
        raise VmError(f"команда должна занимать {COMMAND_SIZE} байта")
    word = int.from_bytes(chunk, BYTE_ORDER)
    opcode = OPCODE_FIELD.extract(word)
    spec = COMMANDS_BY_OPCODE.get(opcode)
    if spec is None:
        raise VmError(f"неизвестный код операции {opcode}")
    fields = {
        bit_field.name: bit_field.extract(word) for bit_field in spec.fields
    }
    return Instruction(spec.mnemonic, fields)
