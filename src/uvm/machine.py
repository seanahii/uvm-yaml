"""Модель учебной виртуальной машины и цикл интерпретации."""

from uvm.decoder import decode_instruction
from uvm.errors import VmError
from uvm.spec import COMMAND_SIZE, REGISTER_COUNT

DATA_MEMORY_SIZE = 1024
WORD_BYTES = 4
WORD_MASK = 0xFFFFFFFF


def bswap(value):
    """Меняет порядок байтов 32-битного слова на обратный.

    Например, ``0x00123456`` превращается в ``0x56341200``.
    """
    raw = (value & WORD_MASK).to_bytes(WORD_BYTES, "little")
    return int.from_bytes(raw, "big")


class Machine:
    """УВМ с раздельными памятью команд и памятью данных.

    Память команд - неизменяемая строка байтов машинного кода.
    Память данных и регистры - списки 32-битных слов.
    """

    def __init__(self, code, data_size=DATA_MEMORY_SIZE):
        """Создаёт машину с программой ``code`` и обнулённой памятью."""
        self.code = bytes(code)
        self.data = [0] * data_size
        self.registers = [0] * REGISTER_COUNT
        self.pc = 0
        self.handlers = {
            "load": self.exec_load,
            "read": self.exec_read,
            "write": self.exec_write,
            "bswap": self.exec_bswap,
        }

    def run(self):
        """Выполняет команды, пока счётчик не дойдёт до конца программы."""
        while self.pc < len(self.code):
            self.step()

    def step(self):
        """Читает, декодирует и выполняет одну команду."""
        chunk = self.code[self.pc:self.pc + COMMAND_SIZE]
        instruction = decode_instruction(chunk)
        handler = self.handlers.get(instruction.mnemonic)
        if handler is None:
            raise VmError(
                f"команда '{instruction.mnemonic}' по адресу {self.pc} "
                "не поддерживается"
            )
        handler(instruction.fields)
        self.pc += COMMAND_SIZE

    def check_address(self, address):
        """Проверяет, что ``address`` лежит внутри памяти данных."""
        if not 0 <= address < len(self.data):
            raise VmError(f"адрес {address} вне памяти данных")

    def load_word(self, address):
        """Возвращает слово из памяти данных по адресу ``address``."""
        self.check_address(address)
        return self.data[address]

    def store_word(self, address, value):
        """Записывает 32-битное ``value`` в память данных."""
        self.check_address(address)
        self.data[address] = value & WORD_MASK

    def exec_load(self, fields):
        """Загрузка константы: ``reg[B] = C``."""
        self.registers[fields["B"]] = fields["C"]

    def exec_read(self, fields):
        """Чтение из памяти: ``reg[C] = mem[reg[B]]``."""
        address = self.registers[fields["B"]]
        self.registers[fields["C"]] = self.load_word(address)

    def exec_write(self, fields):
        """Запись в память: ``mem[reg[C]] = reg[B]``."""
        address = self.registers[fields["C"]]
        self.store_word(address, self.registers[fields["B"]])

    def exec_bswap(self, fields):
        """``mem[reg[D]] = bswap(mem[reg[C] + B])``, B - смещение."""
        source = self.registers[fields["C"]] + fields["B"]
        target = self.registers[fields["D"]]
        self.store_word(target, bswap(self.load_word(source)))


def run_program(code, data_size=DATA_MEMORY_SIZE):
    """Создаёт машину, выполняет ``code`` и возвращает машину."""
    machine = Machine(code, data_size)
    machine.run()
    return machine
