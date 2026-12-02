"""Разобрать программу в формате CSV."""

import csv

from isa import FORMATS


def integer(text):
    """Прочитать десятичное или шестнадцатеричное целое."""
    base = 16 if text.lower().startswith("0x") else 10
    return int(text, base)


def parse_row(row):
    """Преобразовать строку CSV в кортеж полей A, B, C и, при наличии, D."""
    mnemonic, *operands = (entry.strip() for entry in row)
    spec = FORMATS.get(mnemonic)
    if spec is None:
        raise ValueError(f"неизвестная команда {mnemonic!r}")
    if len(operands) != len(spec.widths):
        raise ValueError(f"{mnemonic}: ожидается {len(spec.widths)} полей")
    values = tuple(integer(value) for value in operands)
    for name, value, width in zip("BCD", values, spec.widths):
        if not 0 <= value < (1 << width):
            raise ValueError(f"поле {name}: значение вне диапазона")
    return (spec.opcode, *values)


def parse_program(stream):
    """Разобрать входные строки с указанием места ошибки."""
    reader = csv.reader(stream, strict=True)
    program = []
    try:
        for row in reader:
            if not row or not any(field.strip() for field in row):
                continue
            program.append(parse_row(row))
    except (ValueError, csv.Error) as error:
        raise ValueError(f"строка {reader.line_num}: {error}") from None
    return program
