"""Исполнить команды УВМ и сохранить выбранные ячейки памяти."""

import csv

from isa import BY_OPCODE, LOAD, MEMORY_SIZE, OPCODE_BITS, POPCNT, READ, WRITE

OPCODE_MASK = (1 << OPCODE_BITS) - 1


def decode(memory, pc, program_size):
    """Декодировать команду из общей памяти и вернуть следующий адрес."""
    opcode = memory[pc] & OPCODE_MASK
    spec = BY_OPCODE.get(opcode)
    if spec is None:
        raise ValueError(f"неизвестный код операции {opcode}")
    end = pc + spec.size
    if end > program_size:
        raise ValueError("неполная машинная команда")
    word = int.from_bytes(bytes(memory[pc:end]), "little")
    shift = OPCODE_BITS
    fields = [opcode]
    for width in spec.widths:
        fields.append((word >> shift) & ((1 << width) - 1))
        shift += width
    return fields, end


def checked_address(address):
    """Проверить диапазон адреса общей памяти."""
    if not 0 <= address < MEMORY_SIZE:
        raise ValueError(f"адрес {address} вне памяти")
    return address


def execute(memory, fields):
    """Выполнить одну команду и обновить общую память."""
    opcode, base, *args = fields
    if opcode == LOAD:
        memory[base] = args[0]
    elif opcode == READ:
        target, offset = args
        source = checked_address(memory[base] + offset)
        memory[target] = memory[source]
    elif opcode == WRITE:
        offset, source = args
        target = checked_address(memory[base] + offset)
        memory[target] = memory[source]
    elif opcode == POPCNT:
        memory[base] = memory[args[0]].bit_count()
    else:
        raise ValueError(f"неподдерживаемая операция {opcode}")


def run(program):
    """Загрузить байты в общую память и выполнить программу."""
    if len(program) > MEMORY_SIZE:
        raise ValueError("программа не помещается в память")
    memory = [0] * MEMORY_SIZE
    memory[:len(program)] = program
    pc = 0
    while pc < len(program):
        try:
            fields, next_pc = decode(memory, pc, len(program))
            execute(memory, fields)
        except ValueError as error:
            raise ValueError(f"адрес команды {pc}: {error}") from None
        pc = next_pc
    return memory


def dump_memory(stream, memory, start, end):
    """Вывести ячейки указанного включительного диапазона в CSV."""
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("address", "value"))
    writer.writerows((address, memory[address])
                     for address in range(start, end + 1))
