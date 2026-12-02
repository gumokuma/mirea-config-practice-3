"""Ассемблер учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from assembler import parse_program
from isa import encode, format_fields


def assembler_arguments(parser):
    """Добавить параметры для запуска ассемблера."""
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")


def assemble(args):
    """Собрать программу и показать поля и байты в режиме тестирования."""
    with args.source.open(encoding="utf-8-sig", newline="") as stream:
        program = parse_program(stream)
    encoded = [encode(command) for command in program]
    args.output.write_bytes(b"".join(encoded))
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for command, data in zip(program, encoded):
            octets = ", ".join(f"0x{byte:02X}" for byte in data)
            print(f"{format_fields(command)} | {octets}")


def main():
    """Запустить обработку исходной программы."""
    parser = argparse.ArgumentParser(description=__doc__)
    assembler_arguments(parser)
    try:
        assemble(parser.parse_args())
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
