"""Форматы команд учебной виртуальной машины варианта 15."""

from dataclasses import dataclass

OPCODE_BITS = 5
ADDRESS_BITS = 11
CELL_BITS = 30
OFFSET_BITS = 14
MEMORY_SIZE = 1 << ADDRESS_BITS
CELL_LIMIT = 1 << CELL_BITS
LOAD = 30
READ = 4
WRITE = 28
POPCNT = 11


@dataclass(frozen=True)
class Format:
    """Код операции, размер команды и ширины полей B, C и D."""

    opcode: int
    size: int
    widths: tuple[int, ...]


FORMATS = {
    "load": Format(LOAD, 6, (ADDRESS_BITS, CELL_BITS)),
    "read": Format(READ, 6, (ADDRESS_BITS, ADDRESS_BITS, OFFSET_BITS)),
    "write": Format(WRITE, 6, (ADDRESS_BITS, OFFSET_BITS, ADDRESS_BITS)),
    "popcnt": Format(POPCNT, 4, (ADDRESS_BITS, ADDRESS_BITS)),
}


def format_fields(instruction):
    """Показать поля команды в порядке, принятом в методичке."""
    return ", ".join(
        f"{name}={value}" for name, value in zip("ABCD", instruction)
    )
