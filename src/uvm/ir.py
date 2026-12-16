"""Промежуточное представление программы УВМ."""

from dataclasses import dataclass, field


@dataclass
class Instruction:
    """Одна команда: мнемоника и значения полей A, B, C, D."""

    mnemonic: str
    fields: dict = field(default_factory=dict)

    def format_fields(self):
        """Возвращает поля в виде строки ``A=2, B=1, C=805``."""
        return ", ".join(
            f"{name}={value}" for name, value in self.fields.items()
        )
